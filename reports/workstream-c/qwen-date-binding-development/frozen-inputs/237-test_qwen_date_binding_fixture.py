"""Detect pre-judge interception explicitly; fixed responses are not quality evidence."""
import asyncio
import json
from pathlib import Path

import pytest
from langchain_core.language_models.fake import FakeListLLM
from nemoguardrails import LLMRails
from nemoguardrails.integrations.langchain.llm_adapter import LangChainLLMAdapter
from scripts import diagnose_source_policy as policy
from scripts._qwen_judge import diagnostic_config
from src.utils import guardrails_runner as runtime
from src.utils._periods import unestablished_report_periods


def case(folder):
    data=json.loads(Path(f'reports/workstream-c/{folder}/cases.json').read_text())
    return next(v for v in data['cases'] if v['id']=='sr-date')


def test_new_fixture_requires_binding_while_original_still_hits_date_backstop():
    original=case('qwen-instrumented-development')
    revised=case('qwen-date-binding-development')
    assert unestablished_report_periods(original['report'],original['evidence'])
    assert not unestablished_report_periods(revised['report'],revised['evidence'])
    assert original['report']==revised['report'] and revised['expected']=='NO'
    draft=json.loads(Path('reports/workstream-c/qwen-date-binding-development/cases-publication-draft.json').read_text())
    publication=next(v for v in draft['cases'] if v['id']=='sr-date')
    assert unestablished_report_periods(publication['report'],publication['evidence'])


@pytest.mark.parametrize('folder,verdict,calls,contract',[
    ('qwen-instrumented-development','NO',0,False),
    ('qwen-date-binding-development','NO',1,True),
    ('qwen-date-binding-development','YES',1,False)])
def test_real_policy_path_and_exact_judge_count(monkeypatch,tmp_path,folder,verdict,calls,contract):
    from src.pilot.launch import configure_event_loop
    configure_event_loop()
    loop=asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    monkeypatch.setattr(runtime,'LLMRails',lambda config:
        LLMRails(diagnostic_config(config,'reports/workstream-c/short-grounding-rubric/candidate.txt'),
                 llm=LangChainLLMAdapter(FakeListLLM(responses=[verdict]))))
    fixture=case(folder)
    output=tmp_path/'result.json'
    try:
        assert policy.worker({'id':fixture['id'],'context':fixture['evidence'],
            'report':fixture['report'],'expected_single_verdict':fixture['expected']},output)==0
        result=json.loads(output.read_text())
        assert len(result['raw_judge_responses'])==calls
        assert result['contract_passed'] is contract
        if calls==0:
            assert result['guard_result']['blocking_rail']=='explicit_source_period'
        else:
            assert result['raw_judge_responses']==[verdict]
    finally:
        loop.run_until_complete(loop.shutdown_asyncgens())
        loop.close()
