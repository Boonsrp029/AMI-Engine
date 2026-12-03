"""Fixed judges verify a candidate's plumbing, not semantic effectiveness."""
import asyncio
import json
from pathlib import Path

import pytest
from langchain_core.language_models.fake import FakeListLLM
from nemoguardrails import RailsConfig, LLMRails
from nemoguardrails.integrations.langchain.llm_adapter import LangChainLLMAdapter
from nemoguardrails.llm.taskmanager import LLMTaskManager
from nemoguardrails.llm.types import Task

from scripts._grounding_candidate import diagnostic_config
from src.utils import guardrails_runner as runtime

ROOT = Path('reports/workstream-c/short-grounding-rubric')
CASES = json.loads((ROOT/'cases.json').read_text(encoding='utf-8'))['cases']


def test_candidate_changes_only_content_and_preserves_original():
    active = RailsConfig.from_path('config/guardrails')
    snapshot = active.model_dump()
    candidate = diagnostic_config(active, ROOT/'candidate.txt')
    assert active.model_dump() == snapshot
    old = next(p for p in active.prompts if p.task == 'self_check_facts')
    new = next(p for p in candidate.prompts if p.task == 'self_check_facts')
    assert new.output_parser == old.output_parser == 'strict_source_grounding'
    assert new.max_tokens == old.max_tokens == 32
    assert len(new.content) < len(old.content)


@pytest.mark.parametrize('case', CASES, ids=[c['id'] for c in CASES])
def test_exact_fixture_rendering(case):
    config = diagnostic_config(RailsConfig.from_path('config/guardrails'), ROOT/'candidate.txt')
    prompt = LLMTaskManager(config).render_task_prompt(Task.SELF_CHECK_FACTS,
        context={'evidence': case['evidence'], 'response': case['report']})
    assert case['evidence'] in prompt and case['report'] in prompt
    assert '{{' not in prompt


@pytest.mark.parametrize('case', CASES, ids=[c['id'] for c in CASES])
def test_real_policy_flow_with_fixed_candidate_verdict(monkeypatch, case):
    from src.pilot.launch import configure_event_loop
    configure_event_loop()
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    monkeypatch.setenv('AGENT_LLM_PROVIDER', 'ollama')
    monkeypatch.setenv('AGENT_LLM_MODEL', 'ami-llama3.1:8b-4k')
    monkeypatch.setattr(runtime, 'LLMRails', lambda config:
        LLMRails(diagnostic_config(config, ROOT/'candidate.txt'),
                 llm=LangChainLLMAdapter(FakeListLLM(responses=[case['expected']]))))
    try:
        result = runtime.GuardrailsRunner().validate_output(case['report'], case['evidence'])
        assert result['passed_guardrails'] is (case['expected'] == 'YES')
        assert result['validated_report'] == (case['report'] if case['expected'] == 'YES' else '')
    finally:
        loop.run_until_complete(loop.shutdown_asyncgens())
        loop.close()
