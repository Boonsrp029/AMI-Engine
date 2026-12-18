"""Private one-worker lifeline, not an authorization issuer or network client."""
import hashlib
import hmac
import json
import math
import os
from pathlib import Path
import re
import secrets
import stat
import threading
import time

SCHEMA='ami-render-worker-admission-v1'
FIELDS={'schema','contract_sha256','case_id','parent_pid','case_started_monotonic',
        'batch_started_monotonic','deadline_monotonic','nonce_sha256'}


def prepare(contract_sha,case_id,case_start,batch_start,*,clock=time.monotonic,parent_pid=None):
    case_start,batch_start=float(case_start),float(batch_start)
    deadline=min(case_start+90,batch_start+190)
    if not all(math.isfinite(v) for v in (case_start,batch_start,deadline)) or clock()>=deadline:
        raise TimeoutError('Preparation exhausted original worker deadline')
    nonce=secrets.token_hex(32)
    marker={'schema':SCHEMA,'contract_sha256':contract_sha,'case_id':case_id,
            'parent_pid':os.getpid() if parent_pid is None else parent_pid,
            'case_started_monotonic':case_start,'batch_started_monotonic':batch_start,
            'deadline_monotonic':deadline,'nonce_sha256':hashlib.sha256(nonce.encode()).hexdigest()}
    # The nonce is sent only through the parent's private pipe, never to disk.
    message={'contract_sha256':contract_sha,'case_id':case_id,'parent_pid':marker['parent_pid'],
             'deadline_monotonic':deadline,'nonce':nonce}
    return marker,message


def validate_marker(marker,contract_sha,case_id,*,clock=time.monotonic):
    if (not isinstance(marker,dict) or set(marker)!=FIELDS or marker['schema']!=SCHEMA
        or marker['contract_sha256']!=contract_sha or marker['case_id']!=case_id
        or type(marker['parent_pid']) is not int or marker['parent_pid']<=0
        or not re.fullmatch(r'[a-f0-9]{64}',str(marker['nonce_sha256']))):
        raise ValueError('Invalid supervised worker admission')
    values=[marker[k] for k in ('case_started_monotonic','batch_started_monotonic','deadline_monotonic')]
    if any(type(v) not in (int,float) or not math.isfinite(v) for v in values):
        raise ValueError('Invalid original worker clock')
    case_start,batch_start,deadline=values
    now=clock()
    if (batch_start>case_start or case_start>now or deadline!=min(case_start+90,batch_start+190)
        or now>=deadline):raise TimeoutError('Original worker admission expired or invalid')


def _parent_of_windows(pid):
    # Windows venv redirectors are separate processes; verify the one known
    # launcher hop without a new dependency or arbitrary ancestry allowance.
    if os.name!='nt':raise ValueError('Unexpected worker launcher platform')
    import ctypes
    from ctypes import wintypes
    class Entry(ctypes.Structure):
        _fields_=[('dwSize',wintypes.DWORD),('cntUsage',wintypes.DWORD),
            ('th32ProcessID',wintypes.DWORD),('th32DefaultHeapID',ctypes.c_size_t),
            ('th32ModuleID',wintypes.DWORD),('cntThreads',wintypes.DWORD),
            ('th32ParentProcessID',wintypes.DWORD),('pcPriClassBase',wintypes.LONG),
            ('dwFlags',wintypes.DWORD),('szExeFile',wintypes.WCHAR*260)]
    kernel=ctypes.WinDLL('kernel32',use_last_error=True)
    kernel.CreateToolhelp32Snapshot.argtypes=[wintypes.DWORD,wintypes.DWORD]
    kernel.CreateToolhelp32Snapshot.restype=wintypes.HANDLE
    kernel.Process32FirstW.argtypes=[wintypes.HANDLE,ctypes.POINTER(Entry)]
    kernel.Process32NextW.argtypes=[wintypes.HANDLE,ctypes.POINTER(Entry)]
    kernel.CloseHandle.argtypes=[wintypes.HANDLE]
    handle=kernel.CreateToolhelp32Snapshot(2,0)
    if handle==ctypes.c_void_p(-1).value:raise OSError('Cannot inspect owned worker launcher')
    try:
        row=Entry();row.dwSize=ctypes.sizeof(row)
        found=kernel.Process32FirstW(handle,ctypes.byref(row))
        while found:
            if row.th32ProcessID==pid:return int(row.th32ParentProcessID)
            found=kernel.Process32NextW(handle,ctypes.byref(row))
        raise ValueError('Owned launcher no longer exists')
    finally:kernel.CloseHandle(handle)


def validate_owner(marker,worker_root_pid,*,pid=None,ppid=None,platform=None,parent_lookup=None):
    pid=os.getpid() if pid is None else pid;ppid=os.getppid() if ppid is None else ppid
    platform=os.name if platform is None else platform
    if type(worker_root_pid) is not int or worker_root_pid<=0:raise ValueError('Invalid owned child PID')
    if worker_root_pid==pid and ppid==marker['parent_pid']:return
    if platform=='nt' and worker_root_pid==ppid:
        lookup=_parent_of_windows if parent_lookup is None else parent_lookup
        if lookup(ppid)==marker['parent_pid']:return
    raise ValueError('Worker is outside the admitted supervisor/launcher chain')


class ParentWatch:
    """Pin the original Windows process object; never signal/kill the parent."""
    def __init__(self,pid):
        self.pid=pid;self.handle=None;self.kernel=None
        if os.name=='nt':
            import ctypes
            from ctypes import wintypes
            self.kernel=ctypes.WinDLL('kernel32',use_last_error=True)
            self.kernel.OpenProcess.argtypes=[wintypes.DWORD,wintypes.BOOL,wintypes.DWORD]
            self.kernel.OpenProcess.restype=wintypes.HANDLE
            self.kernel.WaitForSingleObject.argtypes=[wintypes.HANDLE,wintypes.DWORD]
            self.kernel.WaitForSingleObject.restype=wintypes.DWORD
            self.kernel.CloseHandle.argtypes=[wintypes.HANDLE]
            self.handle=self.kernel.OpenProcess(0x00100000,False,pid)  # SYNCHRONIZE only
            if not self.handle:raise OSError('Cannot pin admitted supervisor process')
    def alive(self):
        if os.name=='nt':return self.handle is not None and self.kernel.WaitForSingleObject(self.handle,0)==258
        return os.getppid()==self.pid
    def close(self):
        if self.handle is not None:
            self.kernel.CloseHandle(self.handle);self.handle=None


class Lease:
    """A private anonymous pipe must remain open until the owned child exits.

    Deadline expiry or loss/extra data on the lifeline aborts the child, including
    while HTTP blocks. Closing a child cannot prove backend cancellation.
    """
    def __init__(self,marker,contract_sha,case_id,closed_path,*,fd=0,clock=time.monotonic,
                 abort=os._exit,timer_factory=threading.Timer,parent_watch=ParentWatch):
        validate_marker(marker,contract_sha,case_id,clock=clock)
        if not stat.S_ISFIFO(os.fstat(fd).st_mode):raise ValueError('Private supervisor pipe required')
        self.marker=marker;self.clock=clock;self.closed_path=Path(closed_path);self.fd=fd
        self._done=threading.Event();self._lost=threading.Event();self._expired=threading.Event()
        self._abort=abort;self._timer=None;self._watcher=None;self._parent=None
        if self.closed_path.exists():raise ValueError('Supervisor already closed this attempt')
        self._timer=timer_factory(marker['deadline_monotonic']-clock(),self._deadline)
        self._timer.daemon=True;self._timer.start()
        try:
            raw=bytearray()
            while len(raw)<4096:
                byte=os.read(fd,1)
                if not byte:raise ValueError('Supervisor pipe closed before admission')
                if byte==b'\n':break
                raw.extend(byte)
            else:raise ValueError('Supervisor admission message too large')
            def unique(pairs):
                result={}
                for key,value in pairs:
                    if key in result:raise ValueError('Duplicate supervisor admission field')
                    result[key]=value
                return result
            message=json.loads(raw,object_pairs_hook=unique)
            expected={'contract_sha256':contract_sha,'case_id':case_id,'parent_pid':marker['parent_pid'],
                      'deadline_monotonic':marker['deadline_monotonic']}
            nonce=message.get('nonce') if isinstance(message,dict) else None
            if (not isinstance(message,dict) or set(message)!=set(expected)|{'nonce','worker_root_pid'}
                or any(type(message[k]) is not type(v) or message[k]!=v for k,v in expected.items())
                or not isinstance(nonce,str) or not re.fullmatch(r'[a-f0-9]{64}',nonce)
                or not hmac.compare_digest(hashlib.sha256(nonce.encode()).hexdigest(),marker['nonce_sha256'])):
                raise ValueError('Supervisor admission message mismatch')
            validate_owner(marker,message['worker_root_pid'])
            self._parent=parent_watch(marker['parent_pid'])
            self.assert_live()
            self._watcher=threading.Thread(target=self._watch_pipe,daemon=True)
            self._watcher.start()
        except BaseException:
            self.finish();raise

    def _deadline(self):
        self._expired.set()
        if not self._done.is_set():self._abort(124)

    def _watch_pipe(self):
        try:os.read(self.fd,1)  # EOF or unplanned bytes both close the one-message protocol.
        except OSError:pass
        self._lost.set()
        if not self._done.is_set():self._abort(125)

    def assert_live(self):
        if self._lost.is_set() or self._done.is_set() or self.closed_path.exists():
            raise ValueError('Supervisor lifeline is closed')
        if self._parent is not None and not self._parent.alive():
            raise ValueError('Admitted supervisor process exited')
        if self._expired.is_set() or self.clock()>=self.marker['deadline_monotonic']:
            raise TimeoutError('Original worker deadline exhausted')

    def remaining(self):
        self.assert_live();return self.marker['deadline_monotonic']-self.clock()

    def finish(self):
        self._done.set()
        if self._timer is not None:self._timer.cancel()
        if self._parent is not None:self._parent.close()


def acquire(marker,contract_sha,case_id,closed_path):
    return Lease(marker,contract_sha,case_id,closed_path)
