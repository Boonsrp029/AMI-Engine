"""Inactive instrumented Qwen development diagnostic; inspect by default."""
import time
PROCESS_START=time.monotonic()
import argparse
from contextlib import ExitStack
from functools import wraps
from importlib.metadata import version
import json
from pathlib import Path
import threading

from scripts import diagnose_qwen_grounding as prior
from scripts.diagnose_membership_grounding import write_once
from scripts._judge_supervision import supervise

IDS,VERDICTS,SETTINGS,SNAPSHOT=prior.IDS,prior.VERDICTS,prior.SETTINGS,prior.SNAPSHOT
LIMITS={**prior.LIMITS,'seconds_per_attempt':90,'maximum_wall_seconds':665}
REPLY='Authorize seven instrumented Qwen grounding checks'


def inspect(path,expected):
    c=json.loads(Path(path).read_text(encoding='utf-8'))
    if c.get('contract_sha256')!=expected or prior.canonical_hash(c)!=expected:
        raise ValueError('Frozen instrumented contract changed')
    if (c.get('phase')!='qwen_instrumented_development' or c.get('case_ids')!=IDS
        or c.get('limits')!=LIMITS or c.get('authorization_reply')!=REPLY
        or c.get('model_snapshot')!=SNAPSHOT or c.get('settings')!=SETTINGS):
        raise ValueError('Diagnostic scope changed')
    if any(prior.digest(p)!=sha for p,sha in c['input_sha256'].items()):
        raise ValueError('Pinned input changed')
    if any(version(p)!=v for p,v in c['package_versions'].items()):
        raise ValueError('Environment changed')
    cases=json.loads(Path(c['fixtures']).read_text(encoding='utf-8'))['cases']
    if [v['id'] for v in cases]!=IDS or [v['expected'] for v in cases]!=VERDICTS:
        raise ValueError('Frozen fixture order or expectations changed')
    return c,cases


def check_grant(c,path):
    g=json.loads(Path(path).read_text(encoding='utf-8'))
    if (g.get('contract_sha256')!=c['contract_sha256'] or g.get('case_ids')!=IDS
        or g.get('limits')!=LIMITS or g.get('human_reply')!=REPLY
        or not isinstance(g.get('authorization_reference'),str) or not g['authorization_reference'].strip()):
        raise ValueError('A new direct instrumented diagnostic grant is required')


def worker(c,case):
    out=Path(c['output_directory'])
    cid=case['id']
    marker=json.loads((out/f'started-{cid}.json').read_text())
    if marker.get('contract_sha256')!=c['contract_sha256']:
        raise ValueError('Unadmitted instrumented worker')
    with (out/f'stages-{cid}.jsonl').open('x',encoding='utf-8') as stream, ExitStack() as stack:
        lock=threading.Lock()
        def emit(event,**fields):
            with lock:
                stream.write(json.dumps({'event':event,'process_elapsed_seconds':time.monotonic()-PROCESS_START,
                                         **fields},ensure_ascii=False)+'\n')
                stream.flush()
        emit('imports-start')
        from scripts import _qwen_identity as identity
        from src.utils import guardrails_runner as runtime
        emit('imports-end')
        old_metadata,old_rails=identity.metadata,runtime.LLMRails
        def metadata(endpoint,model=None):
            emit('metadata-start',endpoint=endpoint)
            try:
                value=old_metadata(endpoint,model)
            except BaseException as error:
                emit('metadata-error',endpoint=endpoint,error_type=type(error).__name__)
                raise
            emit('metadata-end',endpoint=endpoint)
            return value
        def rails(config):
            emit('rails-start')
            result=old_rails(config)
            emit('rails-end')
            namespace=result.runtime.action_dispatcher.get_action('self_check_facts').__globals__
            original=namespace['llm_call']
            @wraps(original)
            async def call(*args,**kwargs):
                emit('model-call-start')
                try:
                    response=await original(*args,**kwargs)
                except BaseException as error:
                    emit('model-call-error',error_type=type(error).__name__)
                    raise
                emit('model-call-end',reasoning_present=bool(getattr(response,'reasoning',None)),
                     finish_reason=getattr(response,'finish_reason',None))
                return response
            namespace['llm_call']=call
            stack.callback(namespace.__setitem__,'llm_call',original)
            return result
        identity.metadata,runtime.LLMRails=metadata,rails
        try:
            code=prior.worker(c,case)
            emit('worker-end',returncode=code)
            return code
        except BaseException as error:
            emit('worker-error',error_type=type(error).__name__)
            raise
        finally:
            identity.metadata,runtime.LLMRails=old_metadata,old_rails


def case_gate(out,case):
    rows=[json.loads(line) for line in (out/f"stages-{case['id']}.jsonl").read_text(encoding='utf-8').splitlines()]
    events=[r['event'] for r in rows]
    times=[r['process_elapsed_seconds'] for r in rows]
    return (times==sorted(times) and events[0]=='imports-start' and events[-1]=='worker-end'
        and rows[-1].get('returncode')==0 and events.count('model-call-start')==1
        and events.count('model-call-end')==1 and events.count('metadata-start')==6
        and events.count('metadata-end')==6
        and events.index('model-call-start')<events.index('model-call-end')
        and not next(r for r in rows if r['event']=='model-call-end')['reasoning_present'])


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--contract',required=True,type=Path)
    parser.add_argument('--expected-sha256',required=True)
    parser.add_argument('--execute',action='store_true')
    parser.add_argument('--human-reply')
    parser.add_argument('--authorization-reference')
    parser.add_argument('--worker',choices=IDS,help=argparse.SUPPRESS)
    parser.add_argument('--grant',type=Path)
    args=parser.parse_args(argv)
    c,cases=inspect(args.contract,args.expected_sha256)
    if args.worker:
        if args.grant is None:
            parser.error('Admitted worker requires grant record')
        check_grant(c,args.grant)
        return worker(c,next(v for v in cases if v['id']==args.worker))
    if not args.execute:
        print(json.dumps({'verified':True,'execution_authorized':False,'server_requests':0}))
        return 0
    if args.human_reply!=REPLY or not args.authorization_reference or not args.authorization_reference.strip():
        parser.error('A new direct grant is required')
    grant_path=args.contract.resolve().parent/'grant.json'
    write_once(grant_path,{'contract_sha256':c['contract_sha256'],'case_ids':IDS,'limits':LIMITS,
        'human_reply':args.human_reply,'authorization_reference':args.authorization_reference})
    result=supervise(args.contract,args.expected_sha256,grant_path,inspect=inspect,check_grant=check_grant,
        case_gate=case_gate,worker_module='scripts.diagnose_qwen_timing',limits=LIMITS,started_at=PROCESS_START)
    print(json.dumps(result))
    return 0 if result['failure_case'] is None else 1


if __name__=='__main__':
    raise SystemExit(main())
