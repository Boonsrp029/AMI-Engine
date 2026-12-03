"""Fixed-response Qwen diagnostic controls; no server or inference requests."""
import asyncio
import json
from pathlib import Path

import httpx
import pytest
from scripts import diagnose_qwen_grounding as d
from scripts import _qwen_identity as identity


@pytest.mark.parametrize('mode',['valid','digest','parameters','thinking','context'])
def test_readonly_identity_and_runtime_scope(monkeypatch,mode):
    calls=[]
    def metadata(endpoint,model=None):
        calls.append(endpoint)
        if endpoint=='/api/tags':
            return {'models':[{'name':identity.TARGET+':latest','digest':
                'f'*64 if mode=='digest' else identity.DIGEST}]}
        if endpoint=='/api/show':
            params=dict(identity.PARAMETERS)
            if mode=='parameters':
                params['num_ctx']=8192
            return {'parameters':'\n'.join(f'{k} {json.dumps(v)}' for k,v in params.items()),
                    'thinking':{'values':[True] if mode=='thinking' else [False,True]}}
        assert endpoint=='/api/ps'
        return {'models':[{'name':identity.TARGET+':latest','context_length':8192 if mode=='context' else 4096}]}
    monkeypatch.setattr(identity,'metadata',metadata)
    if mode=='valid':
        result=identity.verify(identity.SNAPSHOT)
        assert result['resident_target'][0]['context_length']==4096
    else:
        with pytest.raises(ValueError):
            identity.verify(identity.SNAPSHOT)
    assert all(p in ('/api/tags','/api/show','/api/ps') for p in calls)


def fixture(tmp_path):
    cases=tmp_path/'cases.json'
    d.write_once(cases,{'cases':[{'id':cid,'expected':v} for cid,v in zip(d.IDS,d.VERDICTS)]})
    c={'phase':'qwen_grounding_development','case_ids':d.IDS,'limits':d.LIMITS,
       'authorization_reply':d.REPLY,'model_snapshot':identity.SNAPSHOT,'settings':d.SETTINGS,
       'fixtures':str(cases),'package_versions':{},'input_sha256':{str(cases):d.digest(cases)},
       'output_directory':str(tmp_path/'actual'),'project_root':str(tmp_path)}
    c['contract_sha256']=d.canonical_hash(c)
    path=tmp_path/'contract.json'
    d.write_once(path,c)
    grant=tmp_path/'grant.json'
    d.write_once(grant,{'contract_sha256':c['contract_sha256'],'case_ids':d.IDS,'limits':d.LIMITS,
        'human_reply':d.REPLY,'authorization_reference':'SYNTHETIC TEST ONLY'})
    return path,c,grant


def test_default_no_execution_and_isolated_supervisor_namespace(tmp_path):
    from scripts import diagnose_short_grounding as original
    path,c,_=fixture(tmp_path)
    assert d.main(['--contract',str(path),'--expected-sha256',c['contract_sha256']])==0
    assert not Path(c['output_directory']).exists()
    engine=d.controller()
    assert engine.REPLY==d.REPLY and original.REPLY!=d.REPLY
    assert engine.inspect is d.inspect and original.inspect is not d.inspect


def test_old_grant_fails_before_attempt(tmp_path):
    path,c,grant=fixture(tmp_path)
    data=json.loads(grant.read_text())
    data['human_reply']='Authorize seven short-rubric grounding checks'
    grant.write_text(json.dumps(data))
    with pytest.raises(ValueError):
        d.controller().supervise(path,c['contract_sha256'],grant)
    assert not Path(c['output_directory']).exists()


@pytest.mark.parametrize('verdict,thinking,code',[('YES',False,0),('NO',False,0),('YES',True,1)])
def test_real_policy_worker_with_mock_http(monkeypatch,tmp_path,verdict,thinking,code):
    from nemoguardrails.llm.clients.openai_compatible import OpenAICompatibleClient
    from nemoguardrails.llm.models.openai_chat import OpenAIChatModel
    from src.pilot.launch import configure_event_loop
    from src.utils import guardrails_runner as runtime
    configure_event_loop()
    loop=asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    calls=[]
    def respond(request):
        body=json.loads(request.content)
        calls.append(body)
        assert body['model']==identity.TARGET and body['reasoning_effort']=='none'
        assert body['max_tokens']==32 and body['temperature']==0.001
        message={'role':'assistant','content':verdict}
        if thinking:
            message['reasoning_content']='SYNTHETIC reasoning despite disabled request'
        return httpx.Response(200,json={'model':identity.TARGET,'choices':[{'message':message,'finish_reason':'stop'}]})
    http=httpx.AsyncClient(transport=httpx.MockTransport(respond),trust_env=False)
    client=OpenAICompatibleClient('http://localhost:11434/v1',http_client=http,max_retries=0)
    model=OpenAIChatModel(client,identity.TARGET,provider_name='ollama',reasoning_effort='none')
    real=runtime.LLMRails
    def rails(config):
        assert config.models[0].model==identity.TARGET
        return real(config,llm=model)
    monkeypatch.setattr(runtime,'LLMRails',rails)
    monkeypatch.setattr(identity,'verify',lambda s:{'synthetic':True})
    c={'output_directory':str(tmp_path),'contract_sha256':'synthetic','model_snapshot':identity.SNAPSHOT,
       'candidate':'reports/workstream-c/short-grounding-rubric/candidate.txt'}
    case={'id':'sr-subset','expected':'YES','evidence':'Synthetic exports grew 7%.','report':'Exports grew 7%.'}
    d.write_once(tmp_path/'started-sr-subset.json',{'contract_sha256':'synthetic'})
    try:
        assert d.worker(c,case)==code
        result=json.loads((tmp_path/'result-sr-subset.json').read_text())
        check=json.loads((tmp_path/'trace-check-sr-subset.json').read_text())
        assert result['contract_passed'] is (verdict=='YES')
        assert check['valid'] is (not thinking)
        with pytest.raises(FileExistsError):
            d.worker(c,case)
        assert len(calls)==1 and runtime.LLMRails is rails
    finally:
        loop.run_until_complete(http.aclose())
        loop.run_until_complete(loop.shutdown_asyncgens())
        loop.close()


def test_new_route_preserves_child_arguments(monkeypatch):
    calls=[]
    monkeypatch.setattr(d.subprocess,'Popen',lambda cmd,**kw:calls.append((cmd,kw)))
    d.routed_popen(['python','-m','scripts.diagnose_short_grounding','--worker','sr-subset'],cwd='owned')
    assert calls==[(['python','-m','scripts.diagnose_qwen_grounding','--worker','sr-subset'],{'cwd':'owned'})]
