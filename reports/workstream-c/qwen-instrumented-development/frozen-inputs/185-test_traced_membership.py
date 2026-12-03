"""Standalone traced-worker integration with fixed responses only."""
import json
from pathlib import Path

import pytest

from scripts import diagnose_traced_membership as traced
from scripts import diagnose_membership_grounding as base


@pytest.mark.parametrize('verdict,expected', [('YES', True), ('NO', False)])
def test_owned_worker_trace_and_policy_with_fixed_response(monkeypatch, tmp_path, verdict, expected):
    import asyncio
    from langchain_core.language_models.fake import FakeListLLM
    from nemoguardrails.integrations.langchain.llm_adapter import LangChainLLMAdapter
    from src.pilot import _model_identity
    from src.pilot.launch import configure_event_loop
    from src.utils import guardrails_runner
    configure_event_loop()
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    real = guardrails_runner.LLMRails
    monkeypatch.setattr(guardrails_runner, 'LLMRails', lambda config:
        real(config, llm=LangChainLLMAdapter(FakeListLLM(responses=[verdict]))))
    monkeypatch.setattr(_model_identity, 'verify_model', lambda snapshot: None)
    c = {'output_directory': str(tmp_path), 'contract_sha256': 'synthetic',
         'model_snapshot': {}, 'settings': {'temperature': 0.001, 'fact_check_max_tokens': 32}}
    case = {'id': 'mg-p01', 'context': 'Synthetic exports rose 7%.',
            'report': 'Synthetic exports rose 7%.', 'expected_single_verdict': 'YES'}
    base.write_once(tmp_path/'started-mg-p01.json', {'contract_sha256': 'synthetic'})
    original_guard = guardrails_runner.GuardrailsRunner
    try:
        assert traced.worker(c, case) == 0
        result = json.loads((tmp_path/'result-mg-p01.json').read_text())
        assert result['contract_passed'] is expected
        assert json.loads((tmp_path/'trace-assessment-mg-p01.json').read_text())['trace_valid']
        with pytest.raises(FileExistsError):
            traced.worker(c, case)
        assert guardrails_runner.GuardrailsRunner is original_guard
    finally:
        loop.run_until_complete(loop.shutdown_asyncgens())
        loop.close()


def test_child_routing_preserves_other_arguments(monkeypatch):
    calls = []
    monkeypatch.setattr(traced.subprocess, 'Popen', lambda cmd, **kw: calls.append((cmd, kw)))
    traced.traced_popen(['python', '-m', 'scripts.diagnose_membership_grounding', '--worker', 'mg-p01'], cwd='owned')
    assert calls == [(['python', '-m', 'scripts.diagnose_traced_membership', '--worker', 'mg-p01'], {'cwd': 'owned'})]
    with pytest.raises(ValueError):
        traced.traced_popen(['python', '-m', 'unrelated'])
