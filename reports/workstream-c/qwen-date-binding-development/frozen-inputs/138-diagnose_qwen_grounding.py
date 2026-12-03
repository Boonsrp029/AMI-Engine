"""Diagnostic-only Qwen worker. Default verification performs no server calls."""
import argparse
from contextlib import ExitStack
from functools import wraps
import importlib.util
from importlib.metadata import version
import json
import os
from pathlib import Path
import subprocess

from scripts.diagnose_membership_grounding import write_once
from scripts.diagnose_short_grounding import IDS, VERDICTS, LIMITS
from scripts._qwen_identity import SNAPSHOT
from src.pilot.subtasks._development_lineage import canonical_hash
from src.pilot.subtasks.qualification import digest

REPLY='Authorize seven Qwen judge grounding checks'
SETTINGS={'context':4096,'temperature':0.001,'fact_check_max_tokens':32,'provider':'ollama',
          'reasoning_effort':'none','client_retries':0}


def inspect(path,expected):
    c=json.loads(Path(path).read_text(encoding='utf-8'))
    if c.get('contract_sha256')!=expected or canonical_hash(c)!=expected:
        raise ValueError('Frozen Qwen contract changed')
    if (c.get('phase')!='qwen_grounding_development' or c.get('case_ids')!=IDS
        or c.get('limits')!=LIMITS or c.get('authorization_reply')!=REPLY or c.get('model_snapshot')!=SNAPSHOT
        or c.get('settings')!=SETTINGS):
        raise ValueError('Qwen diagnostic scope changed')
    if any(digest(p)!=sha for p,sha in c['input_sha256'].items()):
        raise ValueError('Frozen input changed')
    if any(version(p)!=v for p,v in c['package_versions'].items()):
        raise ValueError('Environment changed')
    cases=json.loads(Path(c['fixtures']).read_text(encoding='utf-8'))['cases']
    if [v['id'] for v in cases]!=IDS or [v['expected'] for v in cases]!=VERDICTS:
        raise ValueError('Fixture order or expectations changed')
    return c,cases


def controller():
    path=Path(__file__).with_name('diagnose_short_grounding.py')
    spec=importlib.util.spec_from_file_location('qwen_owned_supervisor',path)
    engine=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(engine)
    # Private module instance; the imported sequential/shared module is untouched.
    engine.inspect,engine.REPLY=inspect,REPLY
    return engine


def routed_popen(command,**kwargs):
    if command[1:3]!=['-m','scripts.diagnose_short_grounding']:
        raise ValueError('Unexpected child command')
    return subprocess.Popen([*command[:2],'scripts.diagnose_qwen_grounding',*command[3:]],**kwargs)


def worker(c,case):
    out=Path(c['output_directory'])
    cid=case['id']
    marker=json.loads((out/f'started-{cid}.json').read_text())
    if marker.get('contract_sha256')!=c['contract_sha256']:
        raise ValueError('Unadmitted worker')
    write_once(out/f'claimed-{cid}.json',{'contract_sha256':c['contract_sha256'],'pid':os.getpid()})
    from scripts._qwen_identity import verify
    from scripts._qwen_judge import diagnostic_config
    from scripts._grounding_trace import capture_fact_check
    from scripts.diagnose_source_policy import worker as policy
    from src.utils import guardrails_runner as runtime
    original=runtime.LLMRails
    trace=out/f'trace-{cid}.jsonl'
    observed=[]
    try:
        write_once(out/f'model-before-{cid}.json',verify(c['model_snapshot']))
        with ExitStack() as stack:
            def rails(config):
                result=original(diagnostic_config(config,c['candidate']))
                namespace=result.runtime.action_dispatcher.get_action('self_check_facts').__globals__
                call=namespace['llm_call']
                @wraps(call)
                async def record(*args,**kwargs):
                    response=await call(*args,**kwargs)
                    observed.append({'reasoning_present':bool(getattr(response,'reasoning',None))})
                    return response
                namespace['llm_call']=record
                stack.callback(namespace.__setitem__,'llm_call',call)
                stack.enter_context(capture_fact_check(trace,action_module=namespace))
                return result
            runtime.LLMRails=rails
            try:
                code=policy({'id':cid,'context':case['evidence'],'report':case['report'],
                             'expected_single_verdict':case['expected']},out/f'result-{cid}.json')
            finally:
                runtime.LLMRails=original
        write_once(out/f'model-after-{cid}.json',verify(c['model_snapshot']))
        rows=[json.loads(line) for line in trace.read_text(encoding='utf-8').splitlines()]
        result=json.loads((out/f'result-{cid}.json').read_text(encoding='utf-8'))
        valid=(len(rows)==2 and rows[0]['event']=='request' and rows[1]['event']=='response'
            and rows[0]['prompt']==result.get('rendered_prompt')
            and rows[0]['llm_params']=={'temperature':0.001,'max_tokens':32}
            and result.get('raw_judge_responses')==[rows[1]['content']]
            and observed==[{'reasoning_present':False}])
        write_once(out/f'trace-check-{cid}.json',{'valid':valid,'sha256':digest(trace),
            'response_observations':observed,'request_defaults':{'reasoning_effort':'none','client_retries':0},
            'boundary':'NeMo llm_call; full provider serialization tested offline only'})
        return code if valid else 1
    except Exception as error:
        write_once(out/f'worker-error-{cid}.json',{'error_type':type(error).__name__,
                                                'response_observations':observed})
        return 1


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--contract',required=True,type=Path)
    parser.add_argument('--expected-sha256',required=True)
    parser.add_argument('--execute',action='store_true')
    parser.add_argument('--human-reply')
    parser.add_argument('--authorization-reference')
    parser.add_argument('--grant',type=Path)
    parser.add_argument('--worker',choices=IDS,help=argparse.SUPPRESS)
    args=parser.parse_args(argv)
    c,cases=inspect(args.contract,args.expected_sha256)
    engine=controller()
    if args.worker:
        if args.grant is None:
            parser.error('Admitted worker needs its recorded grant')
        engine.grant(c,args.grant)
        return worker(c,next(v for v in cases if v['id']==args.worker))
    if not args.execute:
        print(json.dumps({'verified':True,'execution_authorized':False,'server_requests':0}))
        return 0
    if args.human_reply!=REPLY or not args.authorization_reference or not args.authorization_reference.strip():
        parser.error('A new direct inference grant is required')
    grant_path=args.contract.resolve().parent/'grant.json'
    # The grant is closed before the synchronous supervisor call. No writer job.
    write_once(grant_path,{'contract_sha256':c['contract_sha256'],'case_ids':IDS,'limits':LIMITS,
        'human_reply':args.human_reply,'authorization_reference':args.authorization_reference})
    summary=engine.supervise(args.contract,args.expected_sha256,grant_path,popen=routed_popen)
    print(json.dumps(summary))
    return 0 if summary['failure_case'] is None else 1


if __name__=='__main__':
    raise SystemExit(main())
