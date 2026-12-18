"""Inactive native-render diagnostic. Inspect by default; actual grants required.

No server calls at import/inspection. Never creates accepted runtime-parity proof.
"""
import time
PROCESS_START=time.monotonic()
import argparse
import hashlib
from importlib.metadata import version
import json
import os
from pathlib import Path
import subprocess
import sys
from urllib.request import Request,build_opener,ProxyHandler
from src.pilot.subtasks import _qwen_judge_identity as identity
from scripts import _render_supervision as supervision

ROOT=Path(__file__).resolve().parents[1]
IDS=['qr-p01','qr-p02']
RUNTIME='0.40.19'
ASSET_SHA='20fb2a1d3a643c77afd69a41e936b2d7838a8b33726c67d43695c92e34a5e25d'
METADATA_SHA='5d9df24cc135b97ce57d9b8c704fff6c1042f2f4cb6e2786a9233161339f7166'
PACKAGES={'tokenizers','nemoguardrails','httpx','Jinja2'}
REPLY='Authorize two Qwen native-render preflights'
LIMITS={'render_posts':2,'identity_requests':16,'main_workflow_calls':0,'nemo_invocations':0,
        'intended_completion_calls':0,'maximum_inference_capable_posts':2,
        'maximum_unexpected_output_tokens':64,'seconds_per_attempt':90,
        'cleanup_seconds':5,'maximum_wall_seconds':195,'retries':0,'warmups':0}


def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def canonical(value):return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False)

def write_once(path,value):
    with Path(path).open('x',encoding='utf-8') as stream:stream.write(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)+'\n')

def read_json(raw):
    def unique(pairs):
        result={}
        for key,value in pairs:
            if key in result:raise ValueError('Duplicate response field')
            result[key]=value
        return result
    def invalid(value):raise ValueError('Nonfinite JSON value')
    return json.loads(raw,object_pairs_hook=unique,parse_constant=invalid)


def inspect(path,expected):
    path=Path(path).resolve();c=read_json(path.read_bytes())
    calculated=hashlib.sha256(canonical({k:v for k,v in c.items() if k!='contract_sha256'}).encode()).hexdigest()
    if calculated!=expected or c.get('contract_sha256')!=expected:raise ValueError('Contract identity changed')
    if (c.get('schema')!='ami-qwen-render-preflight-v1' or c.get('case_ids')!=IDS
        or canonical(c.get('limits'))!=canonical(LIMITS) or c.get('runtime_version')!=RUNTIME
        or c.get('judge_identity')!=identity.SNAPSHOT or canonical(c.get('model_parameters'))!=canonical(identity.PARAMETERS)
        or c.get('asset_sha256')!=ASSET_SHA or c.get('metadata_sha256')!=METADATA_SHA
        or set(c.get('package_versions',{}))!=PACKAGES
        or c.get('authorization_reply')!=REPLY or Path(c['project_root']).resolve()!=ROOT
        or Path(c['output_directory']).resolve()!=path.parent/'native-observations-v1'):
        raise ValueError('Render diagnostic scope changed')
    required={str(Path(__file__).resolve()),str(Path(c['fixtures']).resolve()),str(Path(c['asset_path']).resolve()),
              str(ROOT/'src/pilot/subtasks/_qwen_judge_identity.py'),str(ROOT/'src/pilot/subtasks/_qwen_prompt_admission.py'),
              str(ROOT/'src/pilot/subtasks/_qwen_safety.py'),str(ROOT/'src/pilot/subtasks/_qwen_source_support.txt'),
              str(ROOT/'scripts/diagnose_membership_grounding.py'),str(ROOT/'scripts/_render_supervision.py')}
    if not required<=set(c['input_sha256']):raise ValueError('Missing frozen diagnostic inputs')
    if c['input_sha256'].get(str(Path(c['asset_path']).resolve()))!=ASSET_SHA:raise ValueError('Counter asset pin changed')
    if any(digest(p)!=sha for p,sha in c['input_sha256'].items()):raise ValueError('Frozen input changed')
    if any(version(p)!=v for p,v in c['package_versions'].items()):raise ValueError('Environment changed')
    fixture_raw=Path(c['fixtures']).read_bytes()
    if hashlib.sha256(fixture_raw).hexdigest()!=c['input_sha256'][str(Path(c['fixtures']).resolve())]:
        raise ValueError('Fixture changed while reading')
    cases=read_json(fixture_raw)['cases']
    if [v['id'] for v in cases]!=IDS:raise ValueError('Fixture roster changed')
    for case in cases:
        if (not isinstance(case.get('prompt'),str) or not case['prompt'] or not isinstance(case.get('expected_frame'),str)
            or hashlib.sha256(case['prompt'].encode()).hexdigest()!=case['receipt']['prompt_sha256']
            or hashlib.sha256(case['expected_frame'].encode()).hexdigest()!=case['receipt']['framed_prompt_sha256']):
            raise ValueError('Fixture prompt identity changed')
    return c,cases


def check_grant(c,path):
    g=read_json(Path(path).read_bytes())
    if (g.get('contract_sha256')!=c['contract_sha256'] or g.get('case_ids')!=IDS or canonical(g.get('limits'))!=canonical(LIMITS)
        or g.get('human_reply')!=REPLY or not isinstance(g.get('authorization_reference'),str)
        or not g['authorization_reference'].strip()):raise ValueError('Matching direct render grant required')


def render_payload(prompt):
    return {'model':identity.MODEL,'messages':[{'role':'user','content':prompt}],
            'temperature':0.001,'max_tokens':32,'reasoning_effort':'none','_debug_render_only':True}


def validate_render(value,case):
    if not isinstance(value,dict) or value.get('model') not in (identity.MODEL,identity.MODEL+':latest'):
        raise ValueError('Unexpected render response model')
    debug=value.get('_debug_info')
    if (not isinstance(debug,dict) or debug.get('rendered_template')!=case['expected_frame']
        or type(debug.get('image_count',0)) is not int or debug.get('image_count',0)!=0):
        raise ValueError('Native frame differs or missing render extension')
    choices=value.get('choices')
    if not isinstance(choices,list) or len(choices)!=1:raise ValueError('Unexpected render choices')
    choice=choices[0]
    if not isinstance(choice,dict):raise ValueError('Invalid render choice')
    message=choice.get('message')
    # The pinned debug handler leaves api.Message at its zero value; the
    # OpenAI converter copies that explicit empty role/content, not a reply.
    if (not isinstance(message,dict) or message.get('role')!=''
        or type(message.get('content')) is not str or message['content']!=''
        or 'finish_reason' not in choice or choice['finish_reason'] is not None):
        raise ValueError('Invalid empty render message')
    for key in ('reasoning','reasoning_content'):
        if key in message and (type(message[key]) is not str or message[key]!=''):
            raise ValueError('Unexpected reasoning during render-only request')
    if 'tool_calls' in message and (type(message['tool_calls']) is not list or message['tool_calls']):
        raise ValueError('Unexpected tool calls during render-only request')
    usage=value.get('usage')
    if (not isinstance(usage,dict) or set(usage)!={'prompt_tokens','completion_tokens','total_tokens'}
        or any(type(v) is not int or v!=0 for v in usage.values())):
        raise ValueError('Invalid zero-usage render record')
    return hashlib.sha256(debug['rendered_template'].encode()).hexdigest()


class CaseHTTP:
    def __init__(self,out,cid,*,lease,opener=None,clock=time.monotonic):
        lease.assert_live()
        self.lease=lease
        self.out,self.cid,self.clock=Path(out),cid,clock
        self.started=clock();self.metadata_calls=0;self.render_calls=0
        self.opener=opener or build_opener(ProxyHandler({}),identity._NoRedirect())
        self.trace=(self.out/(cid+'.http.jsonl')).open('x',encoding='utf-8')
    def emit(self,event,**values):
        self.trace.write(json.dumps({'event':event,'elapsed_seconds':self.clock()-self.started,**values},allow_nan=False)+'\n');self.trace.flush()
    def request(self,path,body=None,*,render=False):
        self.lease.assert_live()
        if render:
            if path!='/v1/chat/completions' or self.render_calls:raise ValueError('Render request ceiling/route')
            if body!=render_payload(body['messages'][0]['content']):raise ValueError('Unexpected render payload')
            self.render_calls+=1
        else:
            if path not in ('/api/version','/api/tags','/api/show','/api/ps') or self.metadata_calls>=8:
                raise ValueError('Identity request ceiling/route')
            if body!=({'model':identity.MODEL} if path=='/api/show' else None):raise ValueError('Unexpected metadata body')
            self.metadata_calls+=1
        remaining=min(90-(self.clock()-self.started),self.lease.remaining())
        if remaining<=0:raise TimeoutError('Case deadline exhausted')
        raw=None if body is None else canonical(body).encode()
        self.emit('request-start',path=path,body_sha256=hashlib.sha256(raw or b'').hexdigest())
        try:
            req=Request(identity.ENDPOINT+path,data=raw,headers={'Content-Type':'application/json'})
            self.lease.assert_live()
            with self.opener.open(req,timeout=min(60 if render else 2,remaining)) as response:
                if response.status!=200:raise ValueError('Direct HTTP200 required')
                data=response.read(2_000_001)
            if len(data)>2_000_000:raise ValueError('Response size exceeded')
            if render:
                with (self.out/(self.cid+'.render.response.bin')).open('xb') as stream:stream.write(data)
            value=read_json(data)
            self.emit('request-end',path=path,response_sha256=hashlib.sha256(data).hexdigest())
            return value
        except Exception as error:
            self.emit('request-error',path=path,error_type=type(error).__name__);raise
    def metadata(self,path,model=None):
        return self.request(path,{'model':model} if model is not None else None)
    def close(self):self.trace.close()


def worker(c,case,*,supervision_factory=None):
    out=Path(c['output_directory']);cid=case['id']
    marker=read_json((out/(cid+'.started.json')).read_bytes())
    if marker.get('contract_sha256')!=c['contract_sha256']:raise ValueError('Unadmitted render worker')
    if (out/(cid+'.claimed.json')).exists():raise FileExistsError('Worker already claimed')
    result={'case_id':cid,'passed':False,'schema':'ami-qwen-native-render-observation-v1',
            'contract_sha256':c['contract_sha256'],'native_token_counts_verified':False,'nemo_invocations':0}
    http=None;lease=None;claimed=False;original=identity._metadata;after_attempted=False
    try:
        acquire=supervision.acquire if supervision_factory is None else supervision_factory
        lease=acquire(marker,c['contract_sha256'],cid,out/(cid+'.closed.json'))
        lease.assert_live()
        write_once(out/(cid+'.claimed.json'),{'pid':os.getpid(),'contract_sha256':c['contract_sha256'],
            'supervisor_nonce_sha256':marker['nonce_sha256']})
        claimed=True
        from src.pilot.subtasks._qwen_prompt_admission import QwenPromptAdmission
        counter=QwenPromptAdmission(c['asset_path'],asset_sha256=c['asset_sha256'],metadata_sha256=c['metadata_sha256'])
        receipt=counter(case['prompt'],completion_tokens=32,context_limit=4096)
        if canonical(receipt)!=canonical(case['receipt']):raise ValueError('Counter receipt changed')
        http=CaseHTTP(out,cid,lease=lease);identity._metadata=http.metadata
        result['identity_before']=identity.verify_qwen(runtime_version=RUNTIME)
        raw=http.request('/v1/chat/completions',render_payload(case['prompt']),render=True)
        result['render_response']=raw
        result['native_framed_prompt_sha256']=validate_render(raw,case)
        after_attempted=True
        result['identity_after']=identity.verify_qwen(runtime_version=RUNTIME)
        lease.assert_live()
        result.update(passed=True,prompt_admission=receipt,native_rendering_verified=True,
                      supervisor_nonce_sha256=marker['nonce_sha256'],deadline_monotonic=marker['deadline_monotonic'])
    except Exception as error:
        result['error_type']=type(error).__name__
        if http is not None and http.render_calls and not after_attempted:
            try:result['identity_after_failure']=identity.verify_qwen(runtime_version=RUNTIME)
            except Exception as secondary:result['identity_after_error_type']=type(secondary).__name__
    finally:
        identity._metadata=original
        if http:
            result.update(metadata_requests=http.metadata_calls,render_posts=http.render_calls)
            try:http.close()
            except Exception as error:result.update(passed=False,cleanup_error_type=type(error).__name__)
        result['worker_elapsed_seconds']=time.monotonic()-PROCESS_START
        if lease is not None:
            try:lease.assert_live()
            except Exception as error:result.update(passed=False,supervision_error_type=type(error).__name__)
        # Only the admitted worker that won the exclusive claim may publish.
        try:
            if claimed:write_once(out/(cid+'.result.json'),result)
        finally:
            if lease is not None:lease.finish()
    return 0 if result['passed'] else 1


def case_gate(c,case):
    out=Path(c['output_directory']);cid=case['id']
    result=read_json((out/(cid+'.result.json')).read_bytes())
    raw=read_json((out/(cid+'.render.response.bin')).read_bytes())
    sha=validate_render(raw,case)
    trace=[read_json(line) for line in (out/(cid+'.http.jsonl')).read_bytes().splitlines()]
    starts=[v for v in trace if v['event']=='request-start'];ends=[v for v in trace if v['event']=='request-end']
    marker=read_json((out/(cid+'.started.json')).read_bytes())
    claim=read_json((out/(cid+'.claimed.json')).read_bytes())
    return (type(claim.get('pid')) is int and claim['pid']>0
        and claim.get('contract_sha256')==c['contract_sha256']
        and claim.get('supervisor_nonce_sha256')==marker['nonce_sha256']
        and not (out/(cid+'.closed.json')).exists()
        and result.get('supervisor_nonce_sha256')==marker['nonce_sha256']
        and result.get('deadline_monotonic')==marker['deadline_monotonic']
        and result.get('case_id')==cid and result.get('contract_sha256')==c['contract_sha256']
        and result.get('passed') is True and result.get('native_framed_prompt_sha256')==sha
        and result.get('native_token_counts_verified') is False and result.get('nemo_invocations')==0
        and result.get('metadata_requests')==8 and result.get('render_posts')==1
        and len(starts)==len(ends)==9 and len(trace)==18
        and [v['path'] for v in starts]==['/api/version','/api/tags','/api/show','/api/ps','/v1/chat/completions','/api/version','/api/tags','/api/show','/api/ps'])


def supervise(c,cases,contract_path,grant_path,*,popen=subprocess.Popen,clock=time.monotonic,cleanup=None,started_at=None):
    if cleanup is None:
        from scripts.diagnose_membership_grounding import cleanup as old_cleanup,terminate_owned
        cleanup=lambda p:old_cleanup(p,terminate_owned,clock)
    check_grant(c,grant_path)
    out=Path(c['output_directory']);out.mkdir(parents=True,exist_ok=False)
    write_once(out/'admission.json',{'contract_sha256':c['contract_sha256'],'grant_sha256':digest(grant_path)})
    started=clock() if started_at is None else started_at;rows=[]
    for case in cases:
        cid=case['id'];process=None;row={'case_id':cid,'passed':False,'worker_launched':False};case_start=clock()
        try:
            inspect(contract_path,c['contract_sha256']);check_grant(c,grant_path)
            marker,message=supervision.prepare(c['contract_sha256'],cid,case_start,started,clock=clock)
            write_once(out/(cid+'.started.json'),marker)
            cmd=[sys.executable,'-m','scripts.diagnose_qwen_native_render','--contract',str(contract_path),'--expected-sha256',c['contract_sha256'],'--worker',cid,'--grant',str(grant_path)]
            with (out/(cid+'.stdout.txt')).open('xb') as stdout,(out/(cid+'.stderr.txt')).open('xb') as stderr:
                if min(90-(clock()-case_start),190-(clock()-started))<=0:raise TimeoutError('Preparation exhausted deadline')
                process=popen(cmd,cwd=str(ROOT),stdin=subprocess.PIPE,stdout=stdout,stderr=stderr,start_new_session=os.name!='nt',creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
                row['worker_launched']=True
                budget=min(90-(clock()-case_start),190-(clock()-started))
                if budget<=0:raise TimeoutError('Parent deadline exhausted')
                message['worker_root_pid']=process.pid
                payload=(canonical(message)+'\n').encode()
                if process.stdin.write(payload)!=len(payload):raise OSError('Incomplete supervisor admission write')
                process.stdin.flush()
                budget=min(marker['deadline_monotonic']-clock(),190-(clock()-started))
                if budget<=0:raise TimeoutError('Original worker deadline exhausted before supervision')
                code=process.wait(timeout=budget);row['returncode']=code
            inspect(contract_path,c['contract_sha256'])
            row['passed']=code==0 and case_gate(c,case) and clock()-case_start<=90 and clock()-started<=195
        except (Exception,KeyboardInterrupt) as error:row['error_type']=type(error).__name__
        finally:
            # Failure to persist the terminal marker must never keep the
            # capability pipe open or skip cleanup of the owned child.
            try:write_once(out/(cid+'.closed.json'),{'contract_sha256':c['contract_sha256'],'state':'supervisor-closed'})
            except Exception as error:
                row.update(passed=False,terminal_artifact_error_type=type(error).__name__)
            finally:
                if process is not None and process.stdin is not None:
                    try:process.stdin.close()
                    except OSError as error:row.update(passed=False,lifeline_close_error_type=type(error).__name__)
                if process is not None and process.poll() is None:
                    row['passed']=False
                    try:row['owned_cleanup_complete']=cleanup(process)
                    except Exception as error:row['owned_cleanup_error_type']=type(error).__name__
        row['elapsed_seconds']=clock()-case_start
        # Terminalization belongs to this attempt's budget, before advancement.
        if row['elapsed_seconds']>90 or clock()-started>195:
            row.update(passed=False,terminal_deadline_exceeded=True)
        rows.append(row)
        if not row['passed']:break
    elapsed=clock()-started
    summary={'contract_sha256':c['contract_sha256'],'cases':rows,'unattempted':[v['id'] for v in cases[len(rows):]],
             'passed':len(rows)==len(cases) and all(v['passed'] and v['elapsed_seconds']<=90 for v in rows) and elapsed<=195,'native_token_counts_verified':False,
             'qualification_complete':False,'workflow_activation':False,'retries':0,'warmups':0,
             'elapsed_seconds':elapsed,'backend_cancellation':'unverified','internal_usage_and_cost':'unavailable'}
    write_once(out/'summary.json',summary);return summary


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--contract',required=True,type=Path);parser.add_argument('--expected-sha256',required=True)
    parser.add_argument('--execute',action='store_true');parser.add_argument('--human-reply');parser.add_argument('--authorization-reference')
    parser.add_argument('--worker',choices=IDS);parser.add_argument('--grant',type=Path)
    args=parser.parse_args(argv);c,cases=inspect(args.contract,args.expected_sha256)
    if args.worker:
        if args.grant is None:parser.error('Worker requires admitted grant')
        check_grant(c,args.grant);return worker(c,next(v for v in cases if v['id']==args.worker))
    if not args.execute:
        print(json.dumps({'verified':True,'execution_authorized':False,'server_requests':0}));return 0
    if args.human_reply!=REPLY or not args.authorization_reference or not args.authorization_reference.strip():parser.error('Direct matching user grant required')
    grant=args.contract.resolve().parent/'render-grant.json'
    write_once(grant,{'contract_sha256':c['contract_sha256'],'case_ids':IDS,'limits':LIMITS,'human_reply':REPLY,'authorization_reference':args.authorization_reference})
    result=supervise(c,cases,args.contract.resolve(),grant,started_at=PROCESS_START)
    print(json.dumps(result));return 0 if result['passed'] else 1


if __name__=='__main__':raise SystemExit(main())
