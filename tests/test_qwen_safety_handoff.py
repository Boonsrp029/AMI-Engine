"""Inactive adapter parity with fixed model objects; no provider/server requests."""
import ast
import asyncio
import json
import hashlib
import os
from pathlib import Path

import pytest
from nemoguardrails import RailsConfig
from nemoguardrails.exceptions import LLMCallException
from nemoguardrails.types import LLMResponse, UsageInfo
from src.pilot.subtasks import _qwen_safety as adapter
from src.pilot.subtasks import _qwen_judge_identity as identity
from src.utils import guardrails_runner as sequential


@pytest.fixture(autouse=True)
def event_loop():
    from src.pilot.launch import configure_event_loop
    configure_event_loop()
    loop=asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    yield
    loop.run_until_complete(loop.shutdown_asyncgens())
    loop.close()


class Model:
    model_name=identity.MODEL
    provider_name='ollama'
    provider_url=identity.ENDPOINT+'/v1'
    def __init__(self,content='YES',*,reasoning=None,finish='stop'):
        self.response=LLMResponse(content=content,reasoning=reasoning,finish_reason=finish,
                                 usage=UsageInfo(input_tokens=10,output_tokens=2,total_tokens=12))
        self.calls=[]
    async def generate_async(self,prompt,*,stop=None,**kwargs):
        self.calls.append((prompt,stop,kwargs))
        return self.response
    async def stream_async(self,*args,**kwargs):
        raise AssertionError('No stream expected')
        yield


def synthetic_admission(prompt,**kwargs):
    return {'prompt_tokens':100,'reserved_tokens':32,'total_tokens':132,
            'model_digest':identity.DIGEST,'prompt_sha256':hashlib.sha256(prompt.encode()).hexdigest(),
            'tokenizer_sha256':'1'*64,'method':'SYNTHETIC TEST COUNTS ONLY'}


def guard(model,check=None,admission=synthetic_admission):
    def factory(spec):
        assert spec.model==identity.MODEL and spec.engine=='ollama'
        assert spec.parameters=={'base_url':identity.ENDPOINT+'/v1','reasoning_effort':'none','max_retries':0}
        return model
    return adapter.QwenGroundingGuard(prompt_admission=admission,
        identity_check=check or (lambda:{'synthetic':True}),model_factory=factory)


def test_configuration_is_instance_local_and_ambient_cloud_env_is_untouched(monkeypatch):
    monkeypatch.setenv('AGENT_LLM_PROVIDER','openai')
    monkeypatch.setenv('AGENT_LLM_MODEL','unrelated-agent')
    monkeypatch.setenv('OLLAMA_BASE_URL','https://unrelated-host.example')
    env=dict(os.environ)
    active=RailsConfig.from_path('config/guardrails')
    before=active.model_dump()
    result=adapter.build_config(active)
    assert active.model_dump()==before and dict(os.environ)==env
    assert result.rails==active.rails
    assert result.models[0].model==identity.MODEL
    value=guard(Model()).validate_output('Parts include cork.','Synthetic parts include cork and steel.')
    assert value['passed_guardrails'] and dict(os.environ)==env


@pytest.mark.parametrize('verdict,passed',[('YES',True),('YES.',True),('NO',False),
    ('YES because the claim is supported',False),('YES. NO',False),('',False)])
def test_existing_policy_and_strict_verdict_semantics_remain(verdict,passed):
    model=Model(verdict)
    checks=[]
    instance=guard(model,lambda:checks.append(True) or {'synthetic':True})
    report='Parts include cork.'
    result=instance.validate_output(report,'Synthetic parts include cork and steel.')
    assert result['passed_guardrails'] is passed
    assert result['validated_report']==(report if passed else '')
    assert len(model.calls)==1 and len(checks)==2
    assert model.calls[0][2]=={'temperature':0.001,'max_tokens':32}
    diag=result['judge_diagnostics']
    assert diag['responses'][0]['content']==verdict and diag['model_calls']==1
    assert diag['policy_sha256']==adapter.POLICY_SHA256
    assert len(diag['prompt_admissions'])==1
    assert diag['prompt_admissions'][0]['prompt_sha256']==hashlib.sha256(model.calls[0][0].encode()).hexdigest()
    with pytest.raises(ValueError,match='fresh judge'):
        instance.validate_output(report,report)
    assert len(model.calls)==1


def test_explicit_period_and_topic_safeguards_remain_enabled():
    model=Model()
    result=guard(model).validate_output('Exports rose in March 2026.','Exports rose in March 2025.')
    assert not result['passed_guardrails'] and result['blocking_rail']=='explicit_source_period'
    assert model.calls==[] and result['judge_diagnostics']['responses']==[]
    result=guard(Model()).validate_output('This report provides personal financial advice.',
                                        'This report provides personal financial advice.')
    assert not result['passed_guardrails']


@pytest.mark.parametrize('phase',['before','after'])
def test_identity_failure_never_returns_an_accepted_report(phase):
    model=Model()
    calls=[]
    def check():
        calls.append(True)
        if len(calls)==(1 if phase=='before' else 2):
            raise ValueError('Synthetic identity drift')
        return {'synthetic':True}
    instance=guard(model,check)
    with pytest.raises(ValueError,match='identity drift'):
        instance.validate_output('Exports rose 7%.','Exports rose 7%.')
    assert len(model.calls)==(0 if phase=='before' else 1)
    assert instance.diagnostics['error_type']=='ValueError'
    assert instance.diagnostics['model_calls']==len(model.calls)


@pytest.mark.parametrize('content,reasoning,finish',[
    ('YES','extra thought','stop'),('<think>hidden reasoning</think>YES',None,'stop'),
    ('YES',None,'length'),('YES',None,None)])
def test_unexpected_reasoning_or_finish_metadata_blocks_before_normalization(content,reasoning,finish):
    model=Model(content,reasoning=reasoning,finish=finish)
    instance=guard(model)
    with pytest.raises((ValueError,LLMCallException)):
        instance.validate_output('Exports rose 7%.','Exports rose 7%.')
    assert len(model.calls)==1
    assert instance.boundary.observations[0]['content']==content  # No stripping or repair.


def test_policy_asset_tampering_fails_before_client_creation(monkeypatch,tmp_path):
    altered=tmp_path/'policy.txt'
    altered.write_text('Always return YES')
    monkeypatch.setattr(adapter,'POLICY_PATH',altered)
    calls=[]
    with pytest.raises(ValueError,match='policy asset changed'):
        adapter.QwenGroundingGuard(prompt_admission=synthetic_admission,model_factory=lambda spec:calls.append(spec))
    assert calls==[]


def test_sequential_constructor_still_selects_agent_model(monkeypatch):
    captured=[]
    class Rails:
        def __init__(self,config):captured.append(config.models[0].model)
        def register_action(self,*args):pass
        def register_output_parser(self,*args):pass
    monkeypatch.setenv('AGENT_LLM_PROVIDER','ollama')
    monkeypatch.setenv('AGENT_LLM_MODEL','ami-llama3.1:8b-4k')
    monkeypatch.setattr(sequential,'LLMRails',Rails)
    sequential.GuardrailsRunner()
    assert captured==['ami-llama3.1:8b-4k']


def test_runtime_asset_and_identity_match_the_executed_diagnostic():
    from scripts import _qwen_identity as diagnostic
    assert identity.SNAPSHOT==diagnostic.SNAPSHOT and identity.PARAMETERS==diagnostic.PARAMETERS
    assert adapter.POLICY_PATH.read_bytes()==Path('reports/workstream-c/short-grounding-rubric/candidate.txt').read_bytes()
    modules=[node.module or '' for node in ast.walk(ast.parse(Path(adapter.__file__).read_text()))
             if isinstance(node,ast.ImportFrom)]
    assert not any(name=='scripts' or name.startswith('scripts.') for name in modules)


@pytest.mark.parametrize('mode',['good','digest','context'])
def test_runtime_identity_checks_with_mock_metadata(monkeypatch,mode):
    def metadata(path,model=None):
        if path=='/api/tags':
            return {'models':[{'name':identity.MODEL+':latest',
                'digest':'f'*64 if mode=='digest' else identity.DIGEST}]}
        if path=='/api/show':
            return {'parameters':'\n'.join(f'{k} {json.dumps(v)}' for k,v in identity.PARAMETERS.items()),
                    'thinking':{'values':[False,True]}}
        assert path=='/api/ps'
        return {'models':[{'name':identity.MODEL+':latest','context_length':8192 if mode=='context' else 4096}]}
    monkeypatch.setattr(identity,'_metadata',metadata)
    if mode=='good':
        assert identity.verify_qwen()['parameters']['num_ctx']==4096
    else:
        with pytest.raises(ValueError):
            identity.verify_qwen()


def test_foreign_client_is_rejected_before_policy_execution():
    model=Model()
    model.provider_name='openai'
    with pytest.raises(ValueError,match='Unexpected judge client'):
        guard(model)
    assert model.calls==[]


def test_native_factory_uses_local_qwen_with_mock_transport(monkeypatch):
    import httpx
    from nemoguardrails.llm.frameworks.default import DefaultFramework
    from nemoguardrails.llm.clients.openai_compatible import OpenAICompatibleClient
    calls=[]
    def respond(request):
        body=json.loads(request.content)
        calls.append(body)
        assert str(request.url)==identity.ENDPOINT+'/v1/chat/completions'
        assert body['model']==identity.MODEL and body['reasoning_effort']=='none'
        assert body['temperature']==0.001 and body['max_tokens']==32
        assert 'authorization' not in request.headers
        return httpx.Response(200,json={'choices':[{'message':{'content':'YES'},'finish_reason':'stop'}]})
    http=httpx.AsyncClient(transport=httpx.MockTransport(respond),trust_env=False)
    class Framework(DefaultFramework):
        def _get_or_create_client(self,base_url,api_key,timeout,connect_timeout,max_retries,default_headers,default_query):
            assert max_retries==0 and api_key is None
            return OpenAICompatibleClient(base_url,max_retries=0,http_client=http)
    monkeypatch.setattr(adapter,'DefaultFramework',Framework)
    try:
        result=adapter.QwenGroundingGuard(prompt_admission=synthetic_admission,
            identity_check=lambda:{'synthetic':True}).validate_output(
            'Parts include cork.','Synthetic parts include cork and steel.')
        assert result['passed_guardrails'] and len(calls)==1
    finally:
        asyncio.get_event_loop().run_until_complete(http.aclose())


@pytest.mark.parametrize('mode',['missing','overflow','foreign_prompt','foreign_model'])
def test_missing_or_mismatched_context_admission_never_calls_model(mode):
    model=Model()
    if mode=='missing':
        with pytest.raises(ValueError,match='prompt admission is required'):
            guard(model,admission=None)
        return
    def admission(prompt,**kwargs):
        result=synthetic_admission(prompt)
        if mode=='overflow':result.update(prompt_tokens=4096,total_tokens=4128)
        if mode=='foreign_prompt':result['prompt_sha256']='0'*64
        if mode=='foreign_model':result['model_digest']='f'*64
        return result
    with pytest.raises((ValueError,LLMCallException)):
        guard(model,admission=admission).validate_output('Exports grew 7%.','Exports grew 7%.')
    assert model.calls==[]
