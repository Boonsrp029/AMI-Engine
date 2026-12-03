"""Owned-process supervision for separately granted standalone judge diagnostics."""
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import sys
import time

from scripts.diagnose_membership_grounding import write_once, cleanup, terminate_owned
from src.pilot.subtasks.qualification import digest


def supervise(path, expected, grant_path, *, inspect, check_grant, case_gate,
              worker_module, limits, popen=subprocess.Popen, clock=time.monotonic,
              terminate=terminate_owned, started_at=None):
    started=clock() if started_at is None else started_at
    c,cases=inspect(path,expected)
    check_grant(c,grant_path)
    out=Path(c['output_directory'])
    out.mkdir(parents=True,exist_ok=False)
    write_once(out/'admission.json',{'contract_sha256':expected,'grant_sha256':digest(grant_path),
        'started_at':datetime.now(timezone.utc).isoformat(),'limits':limits})
    rows=[]
    failure=None
    for case in cases:
        cid,case_start=case['id'],clock()
        row={'case_id':cid,'passed':False,'timed_out':False}
        process=None
        try:
            inspect(path,expected)
            check_grant(c,grant_path)
            write_once(out/f'started-{cid}.json',{'contract_sha256':expected})
            cmd=[sys.executable,'-m',worker_module,'--contract',str(Path(path).resolve()),
                 '--expected-sha256',expected,'--grant',str(Path(grant_path).resolve()),'--worker',cid]
            with (out/f'stdout-{cid}.txt').open('xb') as stdout,(out/f'stderr-{cid}.txt').open('xb') as stderr:
                budget=min(limits['seconds_per_attempt']-(clock()-case_start),
                           limits['maximum_wall_seconds']-(clock()-started))
                if budget<=0:
                    raise subprocess.TimeoutExpired(cmd,budget)
                row['launch_overhead_seconds']=clock()-case_start
                process=popen(cmd,cwd=c['project_root'],stdout=stdout,stderr=stderr,
                    start_new_session=os.name!='nt',creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
                budget=min(limits['seconds_per_attempt']-(clock()-case_start),
                           limits['maximum_wall_seconds']-(clock()-started))
                row['returncode']=process.wait(timeout=max(0,budget))
            result=json.loads((out/f'result-{cid}.json').read_text(encoding='utf-8'))
            trace=json.loads((out/f'trace-check-{cid}.json').read_text(encoding='utf-8'))
            inspect(path,expected)
            complete=case_gate(out,case)
            row['passed']=(row['returncode']==0 and result.get('case_id')==cid
                and result.get('status')=='assessed' and result.get('contract_passed') is True
                and result.get('guard_invocations')==1 and trace.get('valid') is True
                and trace.get('sha256')==digest(out/f'trace-{cid}.jsonl') and complete
                and clock()-case_start<=limits['seconds_per_attempt']
                and clock()-started<=limits['maximum_wall_seconds'])
        except Exception as error:
            row['error_type']=type(error).__name__
            row['timed_out']=isinstance(error,subprocess.TimeoutExpired)
            if process is not None and process.poll() is None:
                row['cleanup_complete']=cleanup(process,terminate,clock)
                row['owned_pid']=process.pid
                row['backend_cancellation_verified']=False
        row['elapsed_seconds']=clock()-case_start
        rows.append(row)
        write_once(out/f'assessment-{cid}.json',row)
        if not row['passed']:
            failure=cid
            break
    summary={'contract_sha256':expected,'status':'failed; allowance closed' if failure else 'passed; allowance closed',
        'failure_case':failure,'cases':rows,
        'unattempted':[case['id'] for case in cases if not (out/f"started-{case['id']}.json").exists()],
        'maximum_wrapper_starts':len(list(out.glob('claimed-*.json'))),'main_workflow_calls':0,
        'elapsed_seconds':clock()-started,'retries':0,'warmups':0,'owner_acceptance':'not assessed',
        'workflow_activation':False,'qualification_complete':False,
        'usage':'Use captured response metadata; complete internal cost and cancellation remain unverified.'}
    write_once(out/'summary.json',summary)
    return summary
