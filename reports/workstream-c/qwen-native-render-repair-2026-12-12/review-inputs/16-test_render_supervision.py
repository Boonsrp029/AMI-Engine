"""Original-deadline/lifeline tests. Synthetic owned processes, never models."""
import json
import os
from pathlib import Path
import queue
import subprocess
import sys
import threading
import time

import pytest
from scripts import _render_supervision as s

SHA='1'*64
CID='qr-p01'
ROOT=Path(__file__).resolve().parents[1]


def admission(now=100):return s.prepare(SHA,CID,now,now,clock=lambda:now,parent_pid=11)


@pytest.mark.parametrize('change',[
    {'parent_pid':True},{'deadline_monotonic':9999},{'nonce_sha256':'bad'},
    {'case_started_monotonic':float('nan')},{'nonce':'not-stored-in-marker'},
])
def test_invalid_admission_never_becomes_a_live_claim(change):
    marker,_=admission();marker.update(change)
    with pytest.raises((ValueError,TimeoutError)):s.validate_marker(marker,SHA,CID,clock=lambda:101)


def test_original_deadline_is_not_reset_on_later_invocation():
    marker,_=admission()
    with pytest.raises(TimeoutError):s.validate_marker(marker,SHA,CID,clock=lambda:191)
    marker,_=s.prepare(SHA,CID,170,0,clock=lambda:170,parent_pid=11)
    assert marker['deadline_monotonic']==190
    with pytest.raises(TimeoutError):s.prepare(SHA,CID,191,0,clock=lambda:191,parent_pid=11)


@pytest.mark.parametrize('pid,ppid,root,platform,parent,valid',[
    (20,11,20,'posix',None,True),(20,12,20,'posix',None,False),
    (30,20,20,'nt',11,True),(30,20,20,'nt',12,False),
    (30,20,20,'posix',11,False),(20,11,True,'nt',11,False),
])
def test_worker_owner_allows_only_direct_child_or_pinned_windows_launcher(pid,ppid,root,platform,parent,valid):
    marker,_=admission()
    def check():s.validate_owner(marker,root,pid=pid,ppid=ppid,platform=platform,parent_lookup=lambda p:parent)
    if valid:check()
    else:
        with pytest.raises(ValueError):check()


class Timer:
    def __init__(self,seconds,callback):self.seconds=seconds;self.callback=callback;self.cancelled=False
    def start(self):pass
    def cancel(self):self.cancelled=True


class Watch:
    def __init__(self,pid):self.live=True;self.closed=False
    def alive(self):return self.live
    def close(self):self.closed=True


@pytest.fixture
def pipe_lease(tmp_path,monkeypatch):
    now=[100.0];marker,message=admission();message['worker_root_pid']=22
    read_fd,write_fd=os.pipe();aborted=[]
    os.write(write_fd,(json.dumps(message)+'\n').encode())
    monkeypatch.setattr(s,'validate_owner',lambda *a,**k:None)
    lease=s.Lease(marker,SHA,CID,tmp_path/'closed.json',fd=read_fd,clock=lambda:now[0],
        abort=aborted.append,timer_factory=Timer,parent_watch=Watch)
    yield lease,now,aborted,write_fd
    lease.finish()
    for fd in (write_fd,read_fd):
        try:os.close(fd)
        except OSError:pass
    lease._watcher.join(timeout=2)


def test_later_http_timeout_uses_remaining_original_deadline(pipe_lease):
    lease,now,aborted,_=pipe_lease
    assert lease.remaining()==90
    now[0]=189
    assert lease.remaining()==1
    now[0]=190
    with pytest.raises(TimeoutError):lease.remaining()
    lease._timer.callback()
    assert aborted==[124]


def test_parent_terminal_marker_fences_even_an_open_pipe(pipe_lease):
    lease,_,_,_=pipe_lease
    lease.closed_path.write_text('{}')
    with pytest.raises(ValueError):lease.assert_live()


def test_pinned_parent_process_death_fences_before_another_request(pipe_lease):
    lease,_,_,_=pipe_lease
    lease._parent.live=False
    with pytest.raises(ValueError,match='process exited'):lease.assert_live()


def test_pipe_eof_aborts_and_revokes_the_claim_without_sleep(pipe_lease):
    lease,_,aborted,write_fd=pipe_lease
    os.close(write_fd);lease._watcher.join(timeout=2)
    assert not lease._watcher.is_alive() and aborted==[125]
    with pytest.raises(ValueError):lease.assert_live()


@pytest.mark.parametrize('mutation',[
    lambda m:m.update(nonce='0'*64),lambda m:m.update(case_id='another'),
    lambda m:m.update(deadline_monotonic=191.0),lambda m:m.update(extra='no'),
])
def test_pipe_message_must_match_the_unpersisted_capability(tmp_path,mutation,monkeypatch):
    marker,message=admission();message['worker_root_pid']=22;mutation(message)
    r,w=os.pipe();os.write(w,(json.dumps(message)+'\n').encode())
    monkeypatch.setattr(s,'validate_owner',lambda *a,**k:None)
    try:
        with pytest.raises(ValueError):s.Lease(marker,SHA,CID,tmp_path/'closed',fd=r,clock=lambda:100,
            abort=lambda code:None,timer_factory=Timer,parent_watch=Watch)
    finally:os.close(r);os.close(w)


def test_regular_file_cannot_impersonate_a_private_pipe(tmp_path):
    marker,message=admission();p=tmp_path/'replay.json';p.write_text(json.dumps(message))
    with p.open('rb') as stream:
        with pytest.raises(ValueError,match='pipe required'):
            s.Lease(marker,SHA,CID,tmp_path/'closed',fd=stream.fileno(),clock=lambda:100)


@pytest.mark.parametrize('mode',['normal','eof'])
def test_real_venv_worker_uses_live_parent_pipe_and_exits_on_loss(tmp_path,mode):
    # No model/controller worker import. The real OS pipe/PID chain is exercised.
    now=time.monotonic();marker,message=s.prepare(SHA,CID,now,now)
    p=tmp_path/'admission.json';p.write_text(json.dumps(marker))
    code='''import json,sys,threading
from pathlib import Path
from scripts import _render_supervision as s
marker=json.loads(Path(sys.argv[1]).read_text())
lease=s.acquire(marker,'1'*64,'qr-p01',Path(sys.argv[1]).with_suffix('.closed'))
print('READY',flush=True)
if sys.argv[2]=='eof':threading.Event().wait()
lease.assert_live();lease.finish()
print('DONE',flush=True)
'''
    process=subprocess.Popen([sys.executable,'-c',code,str(p),mode],cwd=ROOT,
        stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
        creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0,
        start_new_session=os.name!='nt')
    message['worker_root_pid']=process.pid
    lines=queue.Queue()
    def read_ready():lines.put(process.stdout.readline())
    thread=threading.Thread(target=read_ready,daemon=True);thread.start()
    try:
        process.stdin.write((json.dumps(message)+'\n').encode());process.stdin.flush()
        ready=lines.get(timeout=10)
        if ready!=b'READY\n' and ready!=b'READY\r\n':
            process.wait(timeout=5)
            pytest.fail(process.stderr.read().decode(errors='replace'))
        if mode=='eof':process.stdin.close()
        assert process.wait(timeout=10)==(125 if mode=='eof' else 0)
    finally:
        if process.stdin and not process.stdin.closed:process.stdin.close()
        if process.poll() is None:
            from scripts.diagnose_membership_grounding import cleanup,terminate_owned
            assert cleanup(process,terminate_owned,time.monotonic)
        process.stdout.close();process.stderr.close();thread.join(timeout=2)


@pytest.mark.skipif(os.name!='nt',reason='Windows process-object handle semantics')
def test_real_process_watch_is_signalled_after_owned_child_exit():
    process=subprocess.Popen([sys.executable,'-c','import sys; sys.stdin.buffer.read(1)'],
        stdin=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
    watch=s.ParentWatch(process.pid)
    try:
        assert watch.alive()
        process.stdin.close();assert process.wait(timeout=10)==0
        assert not watch.alive()
    finally:
        watch.close()
        if process.poll() is None:process.kill();process.wait(timeout=5)
