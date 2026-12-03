"""Controlled clocks/processes and mocked HTTP only; no actual model calls."""
import asyncio
import json
from pathlib import Path
import subprocess

import httpx
import pytest
from scripts import diagnose_qwen_timing as d
from scripts._judge_supervision import supervise
from scripts import _qwen_identity as identity


def fixture(tmp_path):
    cases=tmp_path/'cases.json'
    d.write_once(cases,{'cases':[{'id':cid,'expected':v} for cid,v in zip(d.IDS,d.VERDICTS)]})
    c={'phase':'qwen_instrumented_development','case_ids':d.IDS,'limits':d.LIMITS,'settings':d.SETTINGS,
       'model_snapshot':d.SNAPSHOT,'authorization_reply':d.REPLY,'package_versions':{},
       'fixtures':str(cases),'input_sha256':{str(cases):d.prior.digest(cases)},
       'project_root':str(tmp_path),'output_directory':str(tmp_path/'actual')}
    c['contract_sha256']=d.prior.canonical_hash(c)
    path,grant=tmp_path/'contract.json',tmp_path/'grant.json'
    d.write_once(path,c)
    d.write_once(grant,{'contract_sha256':c['contract_sha256'],'case_ids':d.IDS,'limits':d.LIMITS,
                       'human_reply':d.REPLY,'authorization_reference':'SYNTHETIC TEST ONLY'})
    return path,c,grant


def run(path,c,grant,**kwargs):
    return supervise(path,c['contract_sha256'],grant,inspect=d.inspect,check_grant=d.check_grant,
        case_gate=lambda out,case:True,worker_module='scripts.diagnose_qwen_timing',limits=d.LIMITS,**kwargs)


def process(c,calls,*,advance=0,clock=None,failed=False,timeout=False):
    class Fake:
        pid=123456
        killed=False
        def __init__(self,cmd,**kwargs):
            assert cmd[2]=='scripts.diagnose_qwen_timing'
            cid=cmd[cmd.index('--worker')+1]
            calls.append(cid)
            out=Path(c['output_directory'])
            d.write_once(out/f'claimed-{cid}.json',{'synthetic':True})
            d.write_once(out/f'result-{cid}.json',{'case_id':cid,'status':'assessed',
                'contract_passed':not failed,'guard_invocations':1})
            trace=out/f'trace-{cid}.jsonl'
            trace.write_text('synthetic trace')
            d.write_once(out/f'trace-check-{cid}.json',{'valid':True,'sha256':d.prior.digest(trace)})
        def wait(self,timeout=None):
            assert timeout is None or 0<=timeout<=90
            if simulate_timeout and not self.killed:
                raise subprocess.TimeoutExpired('synthetic',timeout)
            if clock is not None:
                clock[0]+=advance
            return -9 if self.killed else 0
        def poll(self):
            return None if simulate_timeout and not self.killed else 0
    simulate_timeout=timeout
    return Fake


def test_default_verifies_without_new_execution(tmp_path):
    path,c,_=fixture(tmp_path)
    assert d.main(['--contract',str(path),'--expected-sha256',c['contract_sha256']])==0
    assert not Path(c['output_directory']).exists()


def test_old_grant_rejected_before_output(tmp_path):
    path,c,grant=fixture(tmp_path)
    data=json.loads(grant.read_text())
    data['human_reply']='Authorize seven Qwen judge grounding checks'
    grant.write_text(json.dumps(data))
    with pytest.raises(ValueError):
        run(path,c,grant)
    assert not Path(c['output_directory']).exists()


@pytest.mark.parametrize('duration,passed',[(85,True),(90.001,False)])
def test_new_time_budget_is_explicit_and_strict(tmp_path,duration,passed):
    path,c,grant=fixture(tmp_path)
    calls,clock=[],[0]
    result=run(path,c,grant,popen=process(c,calls,advance=duration,clock=clock),clock=lambda:clock[0])
    assert (result['failure_case'] is None) is passed
    assert calls==(d.IDS if passed else d.IDS[:1])
    assert len(result['unattempted'])==(0 if passed else 6)
    assert result['elapsed_seconds']<=665


def test_source_failure_still_stops_before_second_case_and_cannot_restart(tmp_path):
    path,c,grant=fixture(tmp_path)
    calls=[]
    result=run(path,c,grant,popen=process(c,calls,failed=True),clock=lambda:0)
    assert result['failure_case']=='sr-subset' and calls==['sr-subset']
    with pytest.raises(FileExistsError):
        run(path,c,grant,popen=process(c,calls),clock=lambda:0)
    assert len(calls)==1


def test_timeout_cleanup_is_owned_and_does_not_credit_partial_data(tmp_path):
    path,c,grant=fixture(tmp_path)
    calls,killed=[],[]
    def kill(p,seconds):
        killed.append(p.pid)
        p.killed=True
    result=run(path,c,grant,popen=process(c,calls,timeout=True),clock=lambda:0,terminate=kill)
    assert killed==[123456] and calls==['sr-subset']
    assert result['cases'][0]['timed_out'] and not result['cases'][0]['passed']
    assert result['unattempted']==d.IDS[1:]


def test_batch_entrypoint_budget_cannot_be_reset_after_slow_preparation(tmp_path):
    path,c,grant=fixture(tmp_path)
    calls=[]
    result=run(path,c,grant,popen=process(c,calls),clock=lambda:700,started_at=0)
    assert calls==[] and result['maximum_wrapper_starts']==0
    assert result['cases'][0]['timed_out'] and result['failure_case']=='sr-subset'


def test_actual_policy_and_stage_journal_with_mock_http(monkeypatch,tmp_path):
    from nemoguardrails.llm.clients.openai_compatible import OpenAICompatibleClient
    from nemoguardrails.llm.models.openai_chat import OpenAIChatModel
    from src.pilot.launch import configure_event_loop
    from src.utils import guardrails_runner as runtime
    configure_event_loop()
    loop=asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    endpoints=[]
    def metadata(endpoint,model=None):
        endpoints.append(endpoint)
        if endpoint=='/api/tags':
            return {'models':[{'name':identity.TARGET+':latest','digest':identity.DIGEST}]}
        if endpoint=='/api/show':
            return {'parameters':'\n'.join(f'{k} {json.dumps(v)}' for k,v in identity.PARAMETERS.items()),
                    'thinking':{'values':[False,True]}}
        return {'models':[]}
    monkeypatch.setattr(identity,'metadata',metadata)
    def respond(request):
        body=json.loads(request.content)
        assert body['model']==identity.TARGET and body['reasoning_effort']=='none'
        return httpx.Response(200,json={'choices':[{'message':{'content':'YES'},'finish_reason':'stop'}]})
    http=httpx.AsyncClient(transport=httpx.MockTransport(respond),trust_env=False)
    client=OpenAICompatibleClient('http://localhost:11434/v1',http_client=http,max_retries=0)
    model=OpenAIChatModel(client,identity.TARGET,provider_name='ollama',reasoning_effort='none')
    real=runtime.LLMRails
    def rails(config):
        return real(config,llm=model)
    monkeypatch.setattr(runtime,'LLMRails',rails)
    c={'contract_sha256':'synthetic','output_directory':str(tmp_path),'model_snapshot':d.SNAPSHOT,
       'candidate':'reports/workstream-c/short-grounding-rubric/candidate.txt'}
    case={'id':'sr-subset','expected':'YES','evidence':'Synthetic exports grew 7%.','report':'Exports grew 7%.'}
    d.write_once(tmp_path/'started-sr-subset.json',{'contract_sha256':'synthetic'})
    try:
        assert d.worker(c,case)==0 and d.case_gate(tmp_path,case)
        rows=[json.loads(line) for line in (tmp_path/'stages-sr-subset.jsonl').read_text().splitlines()]
        assert len(endpoints)==6 and sum(r['event']=='model-call-end' for r in rows)==1
        assert rows[-1]['event']=='worker-end'
        assert identity.metadata is metadata and runtime.LLMRails is rails
        with pytest.raises(FileExistsError):
            d.worker(c,case)
        assert len(endpoints)==6
        # A retained response without finalization remains an incomplete case.
        (tmp_path/'stages-sr-subset.jsonl').write_text('\n'.join(json.dumps(r) for r in rows[:-1]))
        assert not d.case_gate(tmp_path,case)
    finally:
        loop.run_until_complete(http.aclose())
        loop.run_until_complete(loop.shutdown_asyncgens())
        loop.close()
