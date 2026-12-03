"""Offline Qwen configuration and mock transport; no model server requests."""
import asyncio
import json
from pathlib import Path

import httpx
import pytest
from nemoguardrails import RailsConfig, LLMRails
from nemoguardrails.llm.clients.openai_compatible import OpenAICompatibleClient
from nemoguardrails.llm.frameworks.default import DefaultFramework
from nemoguardrails.llm.taskmanager import LLMTaskManager
from nemoguardrails.llm.types import Task

from scripts._qwen_judge import TARGET, diagnostic_config, inspect_local_base
from src.utils import guardrails_runner as runtime

RUBRIC = Path('reports/workstream-c/short-grounding-rubric/candidate.txt')


def active_config():
    config = RailsConfig.from_path('config/guardrails')
    shell = object.__new__(runtime.GuardrailsRunner)
    shell.config = config
    # Pure configuration resolution; no LLMRails/provider construction.
    import os
    from unittest.mock import patch
    with patch.dict(os.environ, {'AGENT_LLM_PROVIDER':'ollama', 'AGENT_LLM_MODEL':'ami-llama3.1:8b-4k',
                                 'OLLAMA_BASE_URL':'http://localhost:11434'}):
        shell._configure_model()
    return config


def test_only_diagnostic_judge_changes_and_thinking_is_explicit():
    active = active_config()
    before = active.model_dump()
    candidate = diagnostic_config(active, RUBRIC)
    assert active.model_dump() == before
    assert active.models[0].model == 'ami-llama3.1:8b-4k'
    assert candidate.models[0].model == TARGET
    assert candidate.models[0].parameters == {'base_url':'http://localhost:11434/v1',
                                             'reasoning_effort':'none','max_retries':0}
    assert candidate.lowest_temperature == active.lowest_temperature == 0.001
    fact = next(p for p in candidate.prompts if p.task == 'self_check_facts')
    assert fact.max_tokens == 32 and fact.output_parser == 'strict_source_grounding'
    assert candidate.rails == active.rails


@pytest.mark.parametrize('url', ['https://ollama.com/v1', 'http://other-host/v1'])
def test_nonlocal_configuration_is_rejected(url):
    active = active_config()
    active.models[0].parameters = {'base_url':url}
    with pytest.raises(ValueError):
        diagnostic_config(active, RUBRIC)


@pytest.mark.parametrize('verdict', ['YES','NO'])
def test_qwen_framework_serialization_with_mock_only(verdict):
    config = diagnostic_config(active_config(), RUBRIC)
    prompt = LLMTaskManager(config).render_task_prompt(Task.SELF_CHECK_FACTS,
        context={'evidence':'Synthetic parts include cork and steel.', 'response':'Parts include cork.'})
    calls, client_options = [], []
    def respond(request):
        body = json.loads(request.content)
        calls.append(body)
        assert str(request.url) == 'http://localhost:11434/v1/chat/completions'
        assert body == {'model':TARGET, 'messages':[{'role':'user','content':prompt}],
                        'reasoning_effort':'none','temperature':0.001,'max_tokens':32}
        return httpx.Response(200, json={'model':TARGET, 'choices':[{
            'message':{'role':'assistant','content':verdict}, 'finish_reason':'stop'}]})
    async def run():
        async with httpx.AsyncClient(transport=httpx.MockTransport(respond), trust_env=False) as http:
            framework = DefaultFramework()
            def client(base_url, api_key, timeout, connect_timeout, max_retries, default_headers, default_query):
                client_options.append(max_retries)
                return OpenAICompatibleClient(base_url, api_key=api_key, max_retries=max_retries, http_client=http)
            framework._get_or_create_client = client
            spec = config.models[0]
            model = framework.create_model(spec.model, spec.engine, dict(spec.parameters))
            result = await model.generate_async(prompt, temperature=0.001, max_tokens=32)
            assert result.content == verdict
    asyncio.run(run())
    assert len(calls) == 1 and client_options == [0]


def test_model_definition_is_bounded_and_contains_no_extra_commands():
    lines = Path('reports/workstream-c/qwen-judge-experiment/Modelfile.candidate').read_text().splitlines()
    assert lines == ['FROM qwen3.5:9b','PARAMETER num_ctx 4096',
                     'PARAMETER temperature 0.001','PARAMETER num_predict 32']


def test_tampered_metadata_is_rejected_without_server_access(tmp_path):
    folder = tmp_path/'manifests/registry.ollama.ai/library/qwen3.5'
    folder.mkdir(parents=True)
    (folder/'9b').write_text('{"layers":[]}')
    with pytest.raises(ValueError, match='base identity changed'):
        inspect_local_base(tmp_path)


@pytest.mark.parametrize('verdict', ['YES','NO'])
def test_qwen_fixed_http_response_in_real_output_flow(monkeypatch, verdict):
    from nemoguardrails.llm.models.openai_chat import OpenAIChatModel
    from src.pilot.launch import configure_event_loop
    configure_event_loop()
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    calls = []
    def respond(request):
        body = json.loads(request.content)
        calls.append(body)
        assert body['model'] == TARGET and body['reasoning_effort'] == 'none'
        assert body['temperature'] == 0.001 and body['max_tokens'] == 32
        return httpx.Response(200, json={'model':TARGET, 'choices':[{
            'message':{'role':'assistant','content':verdict}, 'finish_reason':'stop'}]})
    http = httpx.AsyncClient(transport=httpx.MockTransport(respond), trust_env=False)
    client = OpenAICompatibleClient('http://localhost:11434/v1', max_retries=0, http_client=http)
    model = OpenAIChatModel(client, TARGET, provider_name='ollama', reasoning_effort='none')
    monkeypatch.setenv('AGENT_LLM_PROVIDER','ollama')
    monkeypatch.setenv('AGENT_LLM_MODEL','ami-llama3.1:8b-4k')
    monkeypatch.setenv('OLLAMA_BASE_URL','http://localhost:11434')
    monkeypatch.setattr(runtime, 'LLMRails', lambda config:
        LLMRails(diagnostic_config(config, RUBRIC), llm=model))
    try:
        result = runtime.GuardrailsRunner().validate_output('Parts include cork.',
            'Synthetic parts include cork and steel.')
        assert len(calls) == 1
        assert result['passed_guardrails'] is (verdict == 'YES')
        assert result['validated_report'] == ('Parts include cork.' if verdict=='YES' else '')
    finally:
        loop.run_until_complete(http.aclose())
        loop.run_until_complete(loop.shutdown_asyncgens())
        loop.close()
