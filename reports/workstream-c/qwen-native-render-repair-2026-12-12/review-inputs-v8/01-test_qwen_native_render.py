"""Fixed-response transport/admission tests; no Ollama or actual inference."""
import hashlib
import io
import time
import json
from pathlib import Path
import subprocess
from urllib.parse import urlparse
import pytest
from scripts import diagnose_qwen_native_render as d

SYNTHETIC_ASSET=b'SYNTHETIC TEST ASSET; NOT A MODEL TOKENIZER'


def sha(raw):return hashlib.sha256(raw).hexdigest()


@pytest.fixture(autouse=True)
def synthetic_asset_pin(monkeypatch):
    monkeypatch.setattr(d,'ASSET_SHA',sha(SYNTHETIC_ASSET))


def cases():
    # Self-contained transport fixtures: no ignored reports, local models or data.
    result=[]
    for cid,prompt in zip(d.IDS,['Synthetic paper-count control.', 'Synthetic e\u0301 and Thai ข้อมูล control.']):
        frame='Framed '+prompt+' end'
        result.append({'id':cid,'prompt':prompt,'expected_frame':frame,'receipt':{
            'prompt_tokens':100,'reserved_tokens':32,'total_tokens':132,
            'prompt_sha256':sha(prompt.encode()),'framed_prompt_sha256':sha(frame.encode()),
            'model_digest':d.identity.DIGEST,'tokenizer_sha256':d.ASSET_SHA,
            'metadata_section_sha256':d.METADATA_SHA,'counter_version':'SYNTHETIC',
            'renderer_reference':'SYNTHETIC'}})
    return result


def reseal(c):
    import hashlib
    c['contract_sha256']=hashlib.sha256(d.canonical({k:v for k,v in c.items() if k!='contract_sha256'}).encode()).hexdigest()
    return c


def contract(tmp_path):
    fixture=tmp_path/'fixtures.json';fixture.write_text(json.dumps({'cases':cases()}),encoding='utf-8')
    asset=tmp_path/'synthetic-asset.json';asset.write_bytes(SYNTHETIC_ASSET)
    paths=[Path(d.__file__).resolve(),fixture,asset,d.ROOT/'src/pilot/subtasks/_qwen_judge_identity.py',
           d.ROOT/'src/pilot/subtasks/_qwen_prompt_admission.py',d.ROOT/'src/pilot/subtasks/_qwen_safety.py',
           d.ROOT/'src/pilot/subtasks/_qwen_source_support.txt',d.ROOT/'scripts/diagnose_membership_grounding.py',d.ROOT/'scripts/_render_supervision.py']
    c=reseal({'schema':'ami-qwen-render-preflight-v1','case_ids':d.IDS,'limits':d.LIMITS,
        'runtime_version':d.RUNTIME,'judge_identity':d.identity.SNAPSHOT,'model_parameters':d.identity.PARAMETERS,
        'authorization_reply':d.REPLY,'project_root':str(d.ROOT),'output_directory':str(tmp_path/'native-observations-v1'),
        'fixtures':str(fixture),'asset_path':str(asset),'asset_sha256':d.ASSET_SHA,'metadata_sha256':d.METADATA_SHA,
        'package_versions':{p:d.version(p) for p in d.PACKAGES},'input_sha256':{str(p):d.digest(p) for p in paths}})
    path=tmp_path/'contract.json';path.write_text(json.dumps(c),encoding='utf-8');return c,path


def grant(c,path):
    d.write_once(path,{'contract_sha256':c['contract_sha256'],'case_ids':d.IDS,'limits':d.LIMITS,
                      'human_reply':d.REPLY,'authorization_reference':'SYNTHETIC TEST ONLY'})
    return path


class FixedLease:
    """An already-admitted synthetic worker; real pipe admission tested separately."""
    def assert_live(self):pass
    def remaining(self):return 90
    def finish(self):pass


def admitted_marker(c,case):
    now=time.monotonic()
    return d.supervision.prepare(c['contract_sha256'],case['id'],now,now)[0]


def rendered(case):return {'model':d.identity.MODEL,'_debug_info':{'rendered_template':case['expected_frame']},
    'choices':[{'message':{'role':'','content':''},'finish_reason':None}],
    'usage':{'prompt_tokens':0,'completion_tokens':0,'total_tokens':0}}


def test_inspect_and_default_main_never_construct_http(tmp_path,monkeypatch,capsys):
    c,path=contract(tmp_path)
    monkeypatch.setattr(d,'build_opener',lambda *a:pytest.fail('No HTTP during inspect'))
    assert d.main(['--contract',str(path),'--expected-sha256',c['contract_sha256']])==0
    assert json.loads(capsys.readouterr().out)['execution_authorized'] is False
    assert not Path(c['output_directory']).exists() and not (tmp_path/'render-grant.json').exists()


@pytest.mark.parametrize('field,value',[
    ('runtime_version','0.40.18'),('asset_sha256','0'*64),('metadata_sha256','0'*64),
    ('output_directory','/wrong'),('package_versions',{}),('case_ids',['qr-p02','qr-p01']),
    ('limits',{**d.LIMITS,'nemo_invocations':False}),('model_parameters',{**d.identity.PARAMETERS,'num_ctx':4096.0}),
])
def test_changed_scope_rejected_before_http(tmp_path,field,value):
    c,path=contract(tmp_path);c[field]=value;reseal(c);path.write_text(json.dumps(c))
    with pytest.raises(ValueError):d.inspect(path,c['contract_sha256'])


def test_missing_input_and_grant_fail_before_worker(tmp_path):
    c,path=contract(tmp_path);c['input_sha256'].pop(c['asset_path']);reseal(c);path.write_text(json.dumps(c))
    with pytest.raises(ValueError):d.inspect(path,c['contract_sha256'])
    with pytest.raises(FileNotFoundError):d.check_grant(c,tmp_path/'absent-grant.json')


@pytest.mark.parametrize('mutation',[
    lambda v:v.pop('_debug_info'),lambda v:v['_debug_info'].update(rendered_template='invented'),
    lambda v:v['_debug_info'].update(image_count=True),lambda v:v['choices'][0]['message'].update(content='YES'),
    lambda v:v['choices'][0]['message'].update(reasoning='hidden'),lambda v:v['choices'][0].update(finish_reason='stop'),
    lambda v:v['usage'].update(completion_tokens=1),lambda v:v['usage'].update(total_tokens=False),
])
def test_render_validation_rejects_missing_extension_or_generation(mutation):
    case=cases()[0];value=rendered(case);mutation(value)
    with pytest.raises(ValueError):d.validate_render(value,case)


def test_native_frame_must_match_unicode_and_whitespace_exactly():
    case=cases()[1];value=rendered(case)
    assert d.validate_render(value,case)==case['receipt']['framed_prompt_sha256']
    value['_debug_info']['rendered_template']=case['expected_frame'].replace('e\u0301','é')
    with pytest.raises(ValueError):d.validate_render(value,case)


class Response:
    status=200
    def __init__(self,body):self.body=body
    def __enter__(self):return self
    def __exit__(self,*a):pass
    def read(self,n):return self.body[:n]


class Opener:
    def __init__(self,case,bad=False):self.case=case;self.bad=bad;self.requests=[]
    def open(self,req,timeout):
        assert urlparse(req.full_url).netloc=='localhost:11434'
        assert not req.has_header('Authorization') and 0<timeout<=60
        path=urlparse(req.full_url).path;self.requests.append(path)
        if path=='/api/version':value={'version':d.RUNTIME}
        elif path=='/api/tags':value={'models':[{'name':d.identity.MODEL,'digest':d.identity.DIGEST}]}
        elif path=='/api/show':value={'parameters':'\n'.join(k+' '+json.dumps(v) for k,v in d.identity.PARAMETERS.items()),'thinking':{'values':[False]}}
        elif path=='/api/ps':value={'models':[]}
        else:
            assert json.loads(req.data)==d.render_payload(self.case['prompt'])
            value=rendered(self.case)
            if self.bad:value['_debug_info']['rendered_template']='wrong frame'
        return Response(json.dumps(value).encode())


@pytest.mark.parametrize('bad',[False,True])
def test_worker_and_parent_gate_keep_native_origin_separate_from_token_parity(tmp_path,monkeypatch,bad):
    from src.pilot.subtasks import _qwen_prompt_admission as counter_module
    c,path=contract(tmp_path);case=cases()[0]
    out=Path(c['output_directory']);out.mkdir();d.write_once(out/(case['id']+'.started.json'),admitted_marker(c,case))
    class Counter:
        def __init__(self,*a,**k):pass
        def __call__(self,*a,**k):return case['receipt']
    opener=Opener(case,bad);monkeypatch.setattr(d,'build_opener',lambda *a:opener)
    monkeypatch.setattr(counter_module,'QwenPromptAdmission',Counter)
    assert d.worker(c,case,supervision_factory=lambda *a:FixedLease())==(1 if bad else 0)
    row=json.loads((out/(case['id']+'.result.json')).read_text())
    assert row['passed'] is (not bad) and row['native_token_counts_verified'] is False
    assert row['nemo_invocations']==0 and row['render_posts']==1 and row['metadata_requests']==8
    assert len(opener.requests)==9 and (out/(case['id']+'.render.response.bin')).exists()
    if bad:assert 'identity_after_failure' in row
    else:assert d.case_gate(c,case)
    with pytest.raises(FileExistsError):d.worker(c,case,supervision_factory=lambda *a:FixedLease())


def test_http_caps_routes_and_ignores_ambient_proxies(tmp_path,monkeypatch):
    case=cases()[0];opener=Opener(case)
    monkeypatch.setenv('HTTP_PROXY','http://unrelated.invalid')
    seen=[]
    def factory(*handlers):
        assert handlers[0].proxies=={} and isinstance(handlers[1],d.identity._NoRedirect)
        seen.append(True);return opener
    monkeypatch.setattr(d,'build_opener',factory)
    http=d.CaseHTTP(tmp_path,'case',lease=FixedLease())
    try:
        with pytest.raises(ValueError):http.request('/api/generate',{'prompt':'no'})
        http.request('/v1/chat/completions',d.render_payload(case['prompt']),render=True)
        with pytest.raises(ValueError):http.request('/v1/chat/completions',d.render_payload(case['prompt']),render=True)
        assert seen==[True] and len(opener.requests)==1
    finally:http.close()


@pytest.mark.parametrize('wire',[b'{"x":1,"x":2}',b'{"x":NaN}'])
def test_ambiguous_json_rejected(wire):
    with pytest.raises(ValueError):d.read_json(wire)


@pytest.mark.parametrize('fail_first',[False,True])
def test_parent_only_advances_after_first_gate_and_never_claims_qualification(tmp_path,monkeypatch,fail_first):
    c,path=contract(tmp_path);g=grant(c,tmp_path/'grant.json');launched=[]
    monkeypatch.setattr(d,'inspect',lambda *a:(c,cases()))
    monkeypatch.setattr(d,'case_gate',lambda c,case:not fail_first)
    class Process:
        pid=123
        def __init__(self):self.stdin=io.BytesIO()
        def wait(self,timeout):return 0
        def poll(self):return 0
    def popen(*a,**k):launched.append(a[0]);return Process()
    result=d.supervise(c,cases(),path,g,popen=popen,clock=lambda:0,cleanup=lambda p:True)
    assert len(launched)==(1 if fail_first else 2)
    assert result['passed'] is (not fail_first)
    assert result['qualification_complete'] is False and result['native_token_counts_verified'] is False
    assert result['unattempted']==([d.IDS[1]] if fail_first else [])
    with pytest.raises(FileExistsError):d.supervise(c,cases(),path,g,popen=popen,clock=lambda:0,cleanup=lambda p:True)


@pytest.mark.parametrize('elapsed',[191,200])
def test_preparation_deadline_exhaustion_launches_nothing(tmp_path,monkeypatch,elapsed):
    c,path=contract(tmp_path);g=grant(c,tmp_path/'grant.json');launched=[]
    monkeypatch.setattr(d,'inspect',lambda *a:(c,cases()))
    result=d.supervise(c,cases(),path,g,popen=lambda *a,**k:launched.append(True),clock=lambda:elapsed,started_at=0,cleanup=lambda p:True)
    assert launched==[] and not result['passed'] and result['unattempted']==[d.IDS[1]]
    assert not (Path(c['output_directory'])/'qr-p01.started.json').exists()
    assert (Path(c['output_directory'])/'qr-p01.closed.json').exists()


def test_timeout_retains_failure_and_cleans_only_owned_handle(tmp_path,monkeypatch):
    c,path=contract(tmp_path);g=grant(c,tmp_path/'grant.json');owned=[]
    monkeypatch.setattr(d,'inspect',lambda *a:(c,cases()))
    class Process:
        pid=123
        def __init__(self):self.stdin=io.BytesIO()
        def wait(self,timeout):raise subprocess.TimeoutExpired('synthetic',timeout)
        def poll(self):return None
    process=Process()
    result=d.supervise(c,cases(),path,g,popen=lambda *a,**k:process,clock=lambda:0,cleanup=lambda p:owned.append(p) or False)
    assert owned==[process] and not result['passed']
    assert result['cases'][0]['error_type']=='TimeoutExpired'
    assert result['cases'][0]['owned_cleanup_complete'] is False
    assert result['unattempted']==[d.IDS[1]]



def test_metadata_budget_cannot_exceed_eight_calls(tmp_path):
    opener=Opener(cases()[0]);http=d.CaseHTTP(tmp_path,'case',lease=FixedLease(),opener=opener)
    try:
        for _ in range(8):http.request('/api/version')
        with pytest.raises(ValueError):http.request('/api/version')
        assert len(opener.requests)==http.metadata_calls==8
        with pytest.raises(ValueError):http.request('/api/show',{'model':'another-model'})
    finally:http.close()


@pytest.mark.parametrize('mode',['status','large','duplicate'])
def test_invalid_http_response_never_becomes_an_observation(tmp_path,mode):
    class BadOpener:
        def open(self,*args,**kwargs):
            response=Response(b'{"x":1,"x":2}' if mode=='duplicate' else b'x'*2_000_001)
            if mode=='status':response.status=302
            return response
    http=d.CaseHTTP(tmp_path,'case',lease=FixedLease(),opener=BadOpener())
    try:
        with pytest.raises(ValueError):http.request('/v1/chat/completions',d.render_payload('synthetic'),render=True)
        assert http.render_calls==1
        rows=[json.loads(line) for line in (tmp_path/'case.http.jsonl').read_text().splitlines()]
        assert [r['event'] for r in rows]==['request-start','request-error']
        assert not (tmp_path/'case.result.json').exists()
    finally:http.close()


def test_render_redirect_handler_rejects_without_following():
    with pytest.raises(ValueError):d.identity._NoRedirect().redirect_request(None,None,302,'',{},'http://unrelated.invalid')



def test_render_payload_adds_only_debug_flag_to_reviewed_judge_payload():
    from src.pilot.subtasks._qwen_safety import _LocalJudgeFramework
    for case in cases():
        # Bind only: no framework initialization, clients or provider access.
        framework=object.__new__(_LocalJudgeFramework)
        framework.bind_request(case['prompt'])
        admitted=json.loads(framework._admitted_payload)
        assert d.render_payload(case['prompt'])=={**admitted,'_debug_render_only':True}



def test_fixture_replacement_between_hashing_and_parsing_is_rejected(tmp_path,monkeypatch):
    c,path=contract(tmp_path);fixture=Path(c['fixtures']);original=d.digest
    def digest_then_replace(p):
        value=original(p)
        if Path(p)==fixture:
            payload=json.loads(fixture.read_text())
            row=payload['cases'][0]
            row['prompt']+=' changed';row['expected_frame']+=' changed'
            row['receipt']['prompt_sha256']=sha(row['prompt'].encode())
            row['receipt']['framed_prompt_sha256']=sha(row['expected_frame'].encode())
            fixture.write_text(json.dumps(payload),encoding='utf-8')
        return value
    monkeypatch.setattr(d,'digest',digest_then_replace)
    with pytest.raises(ValueError,match='Fixture changed while reading'):
        d.inspect(path,c['contract_sha256'])


@pytest.mark.parametrize('bad_usage',[[],None,'',False,0])
def test_review_p2_false_valued_usage_cannot_release_another_case(bad_usage):
    case=cases()[0];value=rendered(case)
    value['usage']=bad_usage
    with pytest.raises(ValueError):d.validate_render(value,case)


def test_review_p2_missing_message_is_not_a_valid_empty_completion():
    case=cases()[0];value=rendered(case);value['choices']=[{}]
    with pytest.raises(ValueError):d.validate_render(value,case)


def test_review_p1_old_marker_without_live_supervision_cannot_start_http(tmp_path,monkeypatch):
    from src.pilot.subtasks import _qwen_prompt_admission as counter_module
    c,path=contract(tmp_path);case=cases()[0];out=Path(c['output_directory']);out.mkdir()
    d.write_once(out/(case['id']+'.started.json'),{'contract_sha256':c['contract_sha256']})
    class Counter:
        def __init__(self,*a,**k):pass
        def __call__(self,*a,**k):return case['receipt']
    opener=Opener(case)
    monkeypatch.setattr(d,'build_opener',lambda *a:opener)
    monkeypatch.setattr(counter_module,'QwenPromptAdmission',Counter)
    assert d.worker(c,case)!=0
    assert opener.requests==[]
    assert not (out/(case['id']+'.claimed.json')).exists()


@pytest.mark.parametrize('message',[
    None,[],{}, {'role':'','content':None}, {'content':''},
    {'role':'assistant','content':''}, {'role':'','content':False},
    {'role':'','content':'','reasoning':None}, {'role':'','content':'','tool_calls':{}},
])
def test_review_p2_invalid_render_message_shape_is_rejected(message):
    case=cases()[0];value=rendered(case);value['choices'][0]['message']=message
    with pytest.raises(ValueError):d.validate_render(value,case)


@pytest.mark.parametrize('usage',[{}, {'prompt_tokens':0},
    {'prompt_tokens':False,'completion_tokens':0,'total_tokens':0}])
def test_review_p2_incomplete_or_untyped_usage_is_rejected(usage):
    case=cases()[0];value=rendered(case);value['usage']=usage
    with pytest.raises(ValueError):d.validate_render(value,case)



def test_parent_creation_failure_closes_admission_and_never_releases_second_case(tmp_path,monkeypatch):
    c,path=contract(tmp_path);g=grant(c,tmp_path/'grant.json');launched=[]
    monkeypatch.setattr(d,'inspect',lambda *a:(c,cases()))
    def broken(*a,**k):launched.append(True);raise OSError('synthetic creation failure')
    result=d.supervise(c,cases(),path,g,popen=broken,clock=lambda:0,cleanup=lambda p:True)
    out=Path(c['output_directory'])
    assert len(launched)==1 and not result['passed']
    assert result['cases'][0]['worker_launched'] is False
    assert (out/'qr-p01.closed.json').exists() and not (out/'qr-p01.claimed.json').exists()
    assert result['unattempted']==['qr-p02']


def test_parent_gate_rejects_forged_success_with_malformed_native_envelope(tmp_path,monkeypatch):
    c,path=contract(tmp_path);g=grant(c,tmp_path/'grant.json');out=Path(c['output_directory']);launched=[]
    monkeypatch.setattr(d,'inspect',lambda *a:(c,cases()))
    class Process:
        pid=123
        def __init__(self,cid):self.cid=cid;self.stdin=io.BytesIO()
        def wait(self,timeout):
            case=next(v for v in cases() if v['id']==self.cid)
            marker=json.loads((out/(self.cid+'.started.json')).read_text())
            d.write_once(out/(self.cid+'.claimed.json'),{'pid':123,'contract_sha256':c['contract_sha256'],
                'supervisor_nonce_sha256':marker['nonce_sha256']})
            raw=rendered(case);raw.update(choices=[{}],usage=[])
            (out/(self.cid+'.render.response.bin')).write_bytes(json.dumps(raw).encode())
            d.write_once(out/(self.cid+'.result.json'),{'case_id':self.cid,'contract_sha256':c['contract_sha256'],
                'passed':True,'native_framed_prompt_sha256':case['receipt']['framed_prompt_sha256'],
                'native_token_counts_verified':False,'nemo_invocations':0,'metadata_requests':8,'render_posts':1,
                'supervisor_nonce_sha256':marker['nonce_sha256'],'deadline_monotonic':marker['deadline_monotonic']})
            paths=['/api/version','/api/tags','/api/show','/api/ps','/v1/chat/completions','/api/version','/api/tags','/api/show','/api/ps']
            with (out/(self.cid+'.http.jsonl')).open('w') as stream:
                for path in paths:
                    for event in ('request-start','request-end'):stream.write(json.dumps({'event':event,'path':path})+'\n')
            return 0
        def poll(self):return 0
    def popen(cmd,**kwargs):
        cid=cmd[cmd.index('--worker')+1];launched.append(cid);return Process(cid)
    result=d.supervise(c,cases(),path,g,popen=popen,clock=lambda:0,cleanup=lambda p:True)
    assert launched==['qr-p01'] and not result['passed'] and result['unattempted']==['qr-p02']
    assert result['cases'][0]['error_type']=='ValueError'


def test_http_dead_lease_is_rejected_before_counter_or_transport(tmp_path):
    class Dies(FixedLease):
        live=True
        def assert_live(self):
            if not self.live:raise ValueError('synthetic supervisor lost')
    case=cases()[0];opener=Opener(case);lease=Dies()
    http=d.CaseHTTP(tmp_path,'case',lease=lease,opener=opener);lease.live=False
    try:
        with pytest.raises(ValueError):http.request('/v1/chat/completions',d.render_payload(case['prompt']),render=True)
        assert http.render_calls==0 and opener.requests==[]
    finally:http.close()



def test_cooperative_parent_cancel_closes_worker_and_retains_unattempted_case(tmp_path,monkeypatch):
    c,path=contract(tmp_path);g=grant(c,tmp_path/'grant.json');owned=[]
    monkeypatch.setattr(d,'inspect',lambda *a:(c,cases()))
    class Process:
        pid=123
        def __init__(self):self.stdin=io.BytesIO()
        def wait(self,timeout):raise KeyboardInterrupt()
        def poll(self):return None
    process=Process()
    result=d.supervise(c,cases(),path,g,popen=lambda *a,**k:process,clock=lambda:0,cleanup=lambda p:owned.append(p) or True)
    assert owned==[process] and process.stdin.closed
    assert result['cases'][0]['error_type']=='KeyboardInterrupt'
    assert not result['passed'] and result['unattempted']==['qr-p02']
    assert (Path(c['output_directory'])/'qr-p01.closed.json').exists()
    assert (Path(c['output_directory'])/'summary.json').exists()



def test_terminal_artifact_failure_cannot_keep_the_worker_lifeline_open(tmp_path,monkeypatch):
    c,path=contract(tmp_path);g=grant(c,tmp_path/'grant.json');owned=[];original=d.write_once
    monkeypatch.setattr(d,'inspect',lambda *a:(c,cases()))
    def write(path,value):
        if str(path).endswith('.closed.json'):raise OSError('synthetic terminal storage failure')
        return original(path,value)
    monkeypatch.setattr(d,'write_once',write)
    class Process:
        pid=123
        def __init__(self):self.stdin=io.BytesIO()
        def wait(self,timeout):raise subprocess.TimeoutExpired('synthetic',timeout)
        def poll(self):return None
    process=Process()
    result=d.supervise(c,cases(),path,g,popen=lambda *a,**k:process,clock=lambda:0,cleanup=lambda p:owned.append(p) or True)
    assert process.stdin.closed and owned==[process] and not result['passed']
    assert result['cases'][0]['terminal_artifact_error_type']=='OSError'
    assert result['unattempted']==['qr-p02']



def test_review_v7_elapsed_overrun_during_terminalization_blocks_case_two(tmp_path,monkeypatch):
    c,path=contract(tmp_path);g=grant(c,tmp_path/'grant.json');now=[0.0];launched=[];original=d.write_once
    monkeypatch.setattr(d,'inspect',lambda *a:(c,cases()))
    monkeypatch.setattr(d,'case_gate',lambda *a:True)
    def write(path,value):
        original(path,value)
        if str(path).endswith('.closed.json'):now[0]+=2
    monkeypatch.setattr(d,'write_once',write)
    class Process:
        pid=123
        def __init__(self):self.stdin=io.BytesIO()
        def wait(self,timeout):now[0]+=89;return 0
        def poll(self):return 0
    def popen(*a,**k):launched.append(True);return Process()
    result=d.supervise(c,cases(),path,g,popen=popen,clock=lambda:now[0],cleanup=lambda p:True)
    assert len(launched)==1 and result['unattempted']==['qr-p02']
    assert not result['cases'][0]['passed'] and not result['passed']


def test_review_v7_rejected_duplicate_cannot_occupy_canonical_result(tmp_path,monkeypatch):
    from src.pilot.subtasks import _qwen_prompt_admission as counter_module
    c,path=contract(tmp_path);case=cases()[0];out=Path(c['output_directory']);out.mkdir()
    d.write_once(out/(case['id']+'.started.json'),admitted_marker(c,case))
    class Counter:
        def __init__(self,*a,**k):pass
        def __call__(self,*a,**k):return case['receipt']
    opener=Opener(case);original=d.write_once;injected=[]
    monkeypatch.setattr(d,'build_opener',lambda *a:opener)
    monkeypatch.setattr(counter_module,'QwenPromptAdmission',Counter)
    def reject(*args):raise ValueError('synthetic rejected duplicate admission')
    def write(path,value):
        if str(path).endswith('.claimed.json') and not injected:
            injected.append(True)
            assert d.worker(c,case,supervision_factory=reject)==1
            assert not (out/(case['id']+'.result.json')).exists()
        return original(path,value)
    monkeypatch.setattr(d,'write_once',write)
    assert d.worker(c,case,supervision_factory=lambda *a:FixedLease())==0
    assert len(injected)==1 and len(opener.requests)==9 and d.case_gate(c,case)


def test_review_v7_admitted_worker_losing_claim_releases_lease_without_publication(tmp_path,monkeypatch):
    c,path=contract(tmp_path);case=cases()[0];out=Path(c['output_directory']);out.mkdir()
    d.write_once(out/(case['id']+'.started.json'),admitted_marker(c,case))
    original=d.write_once;finished=[]
    class Lease(FixedLease):
        def finish(self):finished.append(True)
    def write(path,value):
        if str(path).endswith('.claimed.json'):raise FileExistsError('Synthetic lost claim race')
        return original(path,value)
    monkeypatch.setattr(d,'write_once',write)
    monkeypatch.setattr(d,'build_opener',lambda *a:pytest.fail('No HTTP without exclusive claim'))
    assert d.worker(c,case,supervision_factory=lambda *a:Lease())==1
    assert finished==[True]
    assert not (out/(case['id']+'.result.json')).exists()
    assert not (out/(case['id']+'.http.jsonl')).exists()
