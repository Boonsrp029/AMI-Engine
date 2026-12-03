"""Fixed-response instrumentation contracts; no live provider or model."""
import asyncio
import json
from types import SimpleNamespace

import pytest

from scripts._grounding_trace import capture_fact_check


def test_captures_exact_options_returns_same_object_and_blocks_second_call(tmp_path):
    calls = []
    result = SimpleNamespace(content='NO', finish_reason='stop', usage=None)
    async def original(llm, prompt, stop=None, llm_params=None):
        calls.append((llm, prompt, stop, llm_params))
        return result
    module = SimpleNamespace(llm_call=original)
    path = tmp_path / 'trace.jsonl'
    client = object()
    with capture_fact_check(path, action_module=module):
        async def run():
            assert await module.llm_call(client, 'Exact source.\nReport?', stop=['END'],
                llm_params={'temperature': 0.001, 'max_tokens': 32}) is result
            with pytest.raises(RuntimeError, match='call limit'):
                await module.llm_call(client, 'Do not run again')
        asyncio.run(run())
    assert module.llm_call is original and len(calls) == 1
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    assert rows[0]['prompt'] == 'Exact source.\nReport?'
    assert rows[0]['stop'] == ['END'] and rows[0]['llm_params']['max_tokens'] == 32
    assert rows[1]['content'] == 'NO' and rows[1]['finish_reason'] == 'stop'
    assert rows[1]['usage'] is None
    with pytest.raises(FileExistsError):
        with capture_fact_check(path, action_module=module):
            pass


def test_failure_record_omits_exception_text_and_restores_hook(tmp_path):
    async def original(llm, prompt, stop=None, llm_params=None):
        raise RuntimeError('SENSITIVE EXCEPTION DETAIL')
    module = SimpleNamespace(llm_call=original)
    path = tmp_path / 'trace.jsonl'
    with pytest.raises(RuntimeError):
        with capture_fact_check(path, action_module=module):
            asyncio.run(module.llm_call(None, 'Public fixture'))
    assert module.llm_call is original
    assert 'SENSITIVE' not in path.read_text()
    assert json.loads(path.read_text().splitlines()[-1])['error_type'] == 'RuntimeError'


@pytest.mark.parametrize('params', [{'api_key': 'secret'}, {'max_tokens': object()}])
def test_unreviewed_values_fail_before_call(tmp_path, params):
    calls = []
    async def original(llm, prompt, stop=None, llm_params=None):
        calls.append(True)
    module = SimpleNamespace(llm_call=original)
    with capture_fact_check(tmp_path / 'trace.jsonl', action_module=module):
        with pytest.raises(ValueError):
            asyncio.run(module.llm_call(None, 'Public fixture', llm_params=params))
    assert not calls


@pytest.mark.parametrize('verdict', ['YES', 'NO'])
def test_real_flow_boundary_records_effective_settings(monkeypatch, tmp_path, verdict):
    from langchain_core.language_models.fake import FakeListLLM
    from nemoguardrails.integrations.langchain.llm_adapter import LangChainLLMAdapter
    from src.pilot.launch import configure_event_loop
    from src.utils import guardrails_runner
    configure_event_loop()
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    real = guardrails_runner.LLMRails
    monkeypatch.setenv('AGENT_LLM_PROVIDER', 'ollama')
    monkeypatch.setenv('AGENT_LLM_MODEL', 'ami-llama3.1:8b-4k')
    monkeypatch.setattr(guardrails_runner, 'LLMRails', lambda config:
        real(config, llm=LangChainLLMAdapter(FakeListLLM(responses=[verdict]))))
    path = tmp_path / 'boundary.jsonl'
    try:
        guard = guardrails_runner.GuardrailsRunner()
        # NeMo loads the registered action dynamically; its globals can differ
        # from an ordinary import of the same package's module.
        action = guard.rails.runtime.action_dispatcher.get_action('self_check_facts')
        with capture_fact_check(path, action_module=action.__globals__):
            result = guard.validate_output(
                'Synthetic exports rose 7%.', 'Synthetic exports rose 7%.')
        rows = [json.loads(line) for line in path.read_text().splitlines()]
        assert len(rows) == 2 and rows[0]['event'] == 'request'
        assert rows[0]['llm_params'] == {'temperature': 0.001, 'max_tokens': 32}
        assert rows[1]['content'] == verdict
        assert result['passed_guardrails'] is (verdict == 'YES')
    finally:
        loop.run_until_complete(loop.shutdown_asyncgens())
        loop.close()
