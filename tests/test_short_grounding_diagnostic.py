"""Synthetic grants and controlled processes never authorize actual inference."""
import asyncio
import json
from pathlib import Path
import subprocess

import pytest
from scripts import diagnose_short_grounding as d


def fixture(tmp_path):
    cases = tmp_path/'cases.json'
    d.write_once(cases, {'cases': [{'id': cid, 'expected': v} for cid, v in zip(d.IDS, d.VERDICTS)]})
    c = {'phase': 'short_rubric_diagnostic', 'case_ids': d.IDS, 'limits': d.LIMITS,
         'authorization_reply': d.REPLY, 'fixtures': str(cases), 'package_versions': {},
         'input_sha256': {str(cases): d.digest(cases)}, 'output_directory': str(tmp_path/'actual'),
         'project_root': str(tmp_path)}
    c['contract_sha256'] = d.canonical_hash(c)
    path, grant = tmp_path/'contract.json', tmp_path/'grant.json'
    d.write_once(path, c)
    d.write_once(grant, {'contract_sha256': c['contract_sha256'], 'case_ids': d.IDS,
        'limits': d.LIMITS, 'human_reply': d.REPLY, 'authorization_reference': 'SYNTHETIC TEST ONLY'})
    return path, c, grant


def process(c, calls, *, fail=False, timeout=False, drift=False):
    class Fake:
        pid = 54321
        killed = False
        def __init__(self, cmd, **kwargs):
            cid = cmd[cmd.index('--worker')+1]
            calls.append(cid)
            out = Path(c['output_directory'])
            d.write_once(out/f'claimed-{cid}.json', {'synthetic': True})
            d.write_once(out/f'result-{cid}.json', {'case_id': cid, 'status': 'assessed',
                'contract_passed': not fail, 'guard_invocations': 1})
            trace = out/f'trace-{cid}.jsonl'
            trace.write_text('synthetic trace')
            d.write_once(out/f'trace-check-{cid}.json', {'valid': True, 'sha256': d.digest(trace)})
            if drift:
                Path(c['fixtures']).write_text('{}')
        def wait(self, timeout=None):
            if simulate_timeout and not self.killed:
                raise subprocess.TimeoutExpired('synthetic', timeout)
            return -9 if self.killed else 0
        def poll(self):
            return -9 if self.killed else (None if simulate_timeout else 0)
    simulate_timeout = timeout
    return Fake


def test_default_and_old_grant_do_not_start_workers(tmp_path):
    path, c, grant = fixture(tmp_path)
    assert d.main(['--contract', str(path), '--expected-sha256', c['contract_sha256']]) == 0
    g = json.loads(grant.read_text())
    g['human_reply'] = 'Authorize three traced membership grounding checks'
    grant.write_text(json.dumps(g))
    with pytest.raises(ValueError, match='direct user grant'):
        d.supervise(path, c['contract_sha256'], grant)
    assert not Path(c['output_directory']).exists()


@pytest.mark.parametrize('mode', ['fail', 'drift'])
def test_first_quality_or_identity_failure_stops_without_retry(tmp_path, mode):
    path, c, grant = fixture(tmp_path)
    calls = []
    result = d.supervise(path, c['contract_sha256'], grant,
        popen=process(c, calls, **{mode: True}), clock=lambda: 0)
    assert calls == ['sr-subset'] and result['failure_case'] == 'sr-subset'
    assert result['unattempted'] == d.IDS[1:]
    expected_error = ValueError if mode == 'drift' else FileExistsError
    with pytest.raises(expected_error):
        d.supervise(path, c['contract_sha256'], grant, popen=process(c, calls))
    assert len(calls) == 1


def test_seven_once_in_order_and_total_usage_not_invented(tmp_path):
    path, c, grant = fixture(tmp_path)
    calls = []
    result = d.supervise(path, c['contract_sha256'], grant, popen=process(c, calls), clock=lambda: 0)
    assert calls == d.IDS and result['unattempted'] == []
    assert result['maximum_wrapper_starts'] == 7 and result['main_workflow_calls'] == 0
    assert not result['qualification_complete'] and result['owner_acceptance'] == 'not assessed'


def test_owned_timeout_cleanup_stops_the_batch(tmp_path):
    path, c, grant = fixture(tmp_path)
    calls, killed = [], []
    def kill(p, seconds):
        killed.append(p.pid)
        p.killed = True
    result = d.supervise(path, c['contract_sha256'], grant,
        popen=process(c, calls, timeout=True), terminate=kill, clock=lambda: 0)
    assert calls == ['sr-subset'] and killed == [54321]
    assert result['cases'][0]['timed_out'] and result['cases'][0]['cleanup_complete']
    assert result['unattempted'] == d.IDS[1:]


@pytest.mark.parametrize('verdict', ['YES', 'NO'])
def test_candidate_worker_changes_only_prompt_and_retains_trace(monkeypatch, tmp_path, verdict):
    from langchain_core.language_models.fake import FakeListLLM
    from nemoguardrails.integrations.langchain.llm_adapter import LangChainLLMAdapter
    from src.utils import guardrails_runner as runtime
    from src.pilot import _model_identity
    from src.pilot.launch import configure_event_loop
    configure_event_loop()
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    real, configs = runtime.LLMRails, []
    def fixed(config):
        configs.append(config)
        return real(config, llm=LangChainLLMAdapter(FakeListLLM(responses=[verdict])))
    monkeypatch.setattr(runtime, 'LLMRails', fixed)
    monkeypatch.setattr(_model_identity, 'verify_model', lambda snapshot: None)
    c = {'output_directory': str(tmp_path), 'contract_sha256': 'synthetic',
         'candidate': 'reports/workstream-c/short-grounding-rubric/candidate.txt', 'model_snapshot': {},
         'settings': {'temperature': 0.001, 'fact_check_max_tokens': 32}}
    case = {'id': 'sr-subset', 'expected': 'YES', 'evidence': 'Synthetic exports grew 7%.',
            'report': 'Synthetic exports grew 7%.'}
    d.write_once(tmp_path/'started-sr-subset.json', {'contract_sha256': 'synthetic'})
    try:
        assert d.worker(c, case) == 0
        result = json.loads((tmp_path/'result-sr-subset.json').read_text())
        assert result['contract_passed'] is (verdict == 'YES')
        assert json.loads((tmp_path/'trace-check-sr-subset.json').read_text())['valid']
        assert 'Do not require completeness' in result['rendered_prompt']
        assert runtime.LLMRails is fixed
        with pytest.raises(FileExistsError):
            d.worker(c, case)
        assert len(configs) == 1
    finally:
        loop.run_until_complete(loop.shutdown_asyncgens())
        loop.close()


def test_candidate_prompt_survives_mock_http_serialization():
    import httpx
    from nemoguardrails import RailsConfig
    from nemoguardrails.llm.clients.openai_compatible import OpenAICompatibleClient
    from nemoguardrails.llm.models.openai_chat import OpenAIChatModel
    from nemoguardrails.llm.taskmanager import LLMTaskManager
    from nemoguardrails.llm.types import Task
    from scripts._grounding_candidate import diagnostic_config
    cases = json.loads(Path('reports/workstream-c/short-grounding-rubric/cases.json').read_text())['cases']
    config = diagnostic_config(RailsConfig.from_path('config/guardrails'),
                               'reports/workstream-c/short-grounding-rubric/candidate.txt')
    prompt = LLMTaskManager(config).render_task_prompt(Task.SELF_CHECK_FACTS,
        context={'evidence': cases[0]['evidence'], 'response': cases[0]['report']})
    calls = []
    def respond(request):
        calls.append(json.loads(request.content))
        assert calls[-1] == {'model': 'ami-llama3.1:8b-4k',
            'messages': [{'role': 'user', 'content': prompt}], 'temperature': 0.001, 'max_tokens': 32}
        return httpx.Response(200, json={'choices': [{'message': {'content': 'YES'}, 'finish_reason': 'stop'}]})
    async def run():
        async with httpx.AsyncClient(transport=httpx.MockTransport(respond)) as http:
            client = OpenAICompatibleClient('http://localhost:11434/v1', http_client=http)
            response = await OpenAIChatModel(client, 'ami-llama3.1:8b-4k', provider_name='ollama').generate_async(
                prompt, temperature=0.001, max_tokens=32)
            assert response.content == 'YES'
    asyncio.run(run())
    assert len(calls) == 1
