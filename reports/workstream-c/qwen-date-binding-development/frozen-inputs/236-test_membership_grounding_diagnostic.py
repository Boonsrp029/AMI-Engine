"""Offline supervision checks; synthetic grants never authorize real inference."""
from datetime import datetime
import json
from pathlib import Path
import subprocess
from zoneinfo import ZoneInfo

import pytest

from scripts import diagnose_membership_grounding as diagnostic
from src.pilot.subtasks._development_lineage import canonical_hash


def fixture(tmp_path, *, old_capture=False):
    fixtures = tmp_path / 'fixtures.json'
    fixtures.write_text(json.dumps({'cases': [{'id': cid, 'context': 'Synthetic evidence',
        'report': 'Synthetic report', 'expected_single_verdict': verdict}
        for cid, verdict in zip(diagnostic.CASE_IDS, ('YES', 'NO', 'YES'), strict=True)]}))
    contract = {'case_ids': diagnostic.CASE_IDS, 'fixtures': str(fixtures),
        'limits': diagnostic.LIMITS, 'input_sha256': {str(fixtures): diagnostic.digest(fixtures)},
        'project_root': str(tmp_path), 'output_directory': str(tmp_path / 'actual'),
        'authorization_reply': 'SYNTHETIC TEST ONLY',
        'capture_date': '1999-01-01' if old_capture else datetime.now(ZoneInfo('Asia/Bangkok')).date().isoformat()}
    contract['contract_sha256'] = canonical_hash(contract)
    path = tmp_path / 'contract.json'
    path.write_text(json.dumps(contract))
    grant = tmp_path / 'synthetic-grant.json'
    grant.write_text(json.dumps({'contract_sha256': contract['contract_sha256'],
        'case_ids': contract['case_ids'], 'limits': contract['limits'], 'human_reply': contract['authorization_reply'],
        'authorization_reference': 'SYNTHETIC TEST ONLY; no real permission'}))
    return path, contract, grant


def fake_process(contract, calls, *, fail_first=False, timeout=False, malformed=False, drift=False):
    class Process:
        pid = 12345
        terminated = False
        def __init__(self, command, **kwargs):
            cid = command[command.index('--worker') + 1]
            calls.append(cid)
            self.command = command
            expected = 'NO' if cid == 'mg-n01' else 'YES'
            result = {'case_id': cid, 'status': 'assessed', 'guard_invocations': 1,
                      'contract_passed': not (fail_first and cid == 'mg-p01'), 'expected': expected}
            path = Path(contract['output_directory']) / f'result-{cid}.json'
            path.write_text('partial JSON' if malformed else json.dumps(result))
            if drift:
                Path(contract['fixtures']).write_text('{}')
        def wait(self, timeout=None):
            if timeout is not None and not self.terminated and simulate_timeout:
                raise subprocess.TimeoutExpired(self.command, timeout)
            return -9 if self.terminated else 0
        def poll(self):
            return -9 if self.terminated else 0
    simulate_timeout = timeout
    return Process


def test_default_cli_only_verifies_without_worker(tmp_path):
    path, contract, _ = fixture(tmp_path)
    assert diagnostic.main(['--contract', str(path), '--expected-sha256', contract['contract_sha256']]) == 0
    assert not Path(contract['output_directory']).exists()


def test_changed_environment_version_fails_before_output(tmp_path):
    path, contract, _ = fixture(tmp_path)
    contract['package_versions'] = {'pydantic': '0.0.0-synthetic-mismatch'}
    contract['contract_sha256'] = canonical_hash(contract)
    path.write_text(json.dumps(contract))
    with pytest.raises(ValueError, match='environment versions changed'):
        diagnostic.inspect(path, contract['contract_sha256'])
    assert not Path(contract['output_directory']).exists()


@pytest.mark.parametrize('reason', ['missing', 'mismatched', 'scope'])
def test_missing_stale_or_wrong_grant_cannot_create_output(tmp_path, reason):
    path, contract, grant = fixture(tmp_path)
    if reason == 'missing':
        grant = tmp_path / 'absent.json'
    if reason == 'mismatched':
        value = json.loads(grant.read_text())
        value['contract_sha256'] = 'f' * 64
        grant.write_text(json.dumps(value))
    if reason == 'scope':
        value = json.loads(grant.read_text())
        value['limits'] = {**contract['limits'], 'nemo_invocations': 99}
        grant.write_text(json.dumps(value))
    calls = []
    with pytest.raises((FileNotFoundError, ValueError)):
        diagnostic.supervise(path, contract['contract_sha256'], grant,
            popen=fake_process(contract, calls), clock=lambda: 0)
    assert calls == [] and not Path(contract['output_directory']).exists()


def test_quality_failure_stops_after_first_completed_worker(tmp_path):
    path, contract, grant = fixture(tmp_path)
    calls = []
    result = diagnostic.supervise(path, contract['contract_sha256'], grant,
        popen=fake_process(contract, calls, fail_first=True), clock=lambda: 0)
    assert calls == ['mg-p01']
    assert result['status'] == 'failed; allowance closed'
    assert result['unattempted'] == ['mg-n01', 'mg-r01']
    with pytest.raises(FileExistsError):
        diagnostic.supervise(path, contract['contract_sha256'], grant, popen=fake_process(contract, calls))
    assert len(calls) == 1


def test_worker_claim_prevents_duplicate_start_when_result_is_missing(monkeypatch, tmp_path):
    from src.pilot import _model_identity
    from scripts import diagnose_source_policy

    _, contract, _ = fixture(tmp_path)
    contract['model_snapshot'] = {'synthetic': True}
    output = Path(contract['output_directory'])
    output.mkdir()
    diagnostic.write_once(output / 'started-mg-p01.json', {'contract_sha256': contract['contract_sha256']})
    metadata, judges = [], []
    monkeypatch.setattr(_model_identity, 'verify_model', lambda value: metadata.append(value))
    def fixed(case, result):
        judges.append(case['id'])
        return 0  # Simulate a missing result after the admitted call.
    monkeypatch.setattr(diagnose_source_policy, 'worker', fixed)
    case = {'id': 'mg-p01'}
    assert diagnostic.worker(contract, case) == 0
    with pytest.raises(FileExistsError):
        diagnostic.worker(contract, case)
    assert judges == ['mg-p01'] and len(metadata) == 2
    assert not (output / 'result-mg-p01.json').exists()


def test_negative_control_passes_only_as_declared_and_order_is_preserved(tmp_path):
    path, contract, grant = fixture(tmp_path)
    calls = []
    result = diagnostic.supervise(path, contract['contract_sha256'], grant,
        popen=fake_process(contract, calls), clock=lambda: 0)
    assert calls == diagnostic.CASE_IDS
    assert result['status'] == 'passed' and result['unattempted'] == []
    assert result['maximum_nemo_invocation_starts'] == 3 and result['main_workflow_calls'] == 0
    assert result['owner_acceptance'] == 'not assessed'


def test_fixed_source_evidence_is_not_expired_by_its_capture_date(tmp_path):
    path, contract, grant = fixture(tmp_path, old_capture=True)
    calls = []
    result = diagnostic.supervise(path, contract['contract_sha256'], grant,
        popen=fake_process(contract, calls), clock=lambda: 0)
    assert result['status'] == 'passed' and calls == diagnostic.CASE_IDS


def test_timeout_retains_result_closes_once_and_targets_its_owned_worker(tmp_path):
    path, contract, grant = fixture(tmp_path)
    calls, killed = [], []
    def terminate(process, seconds):
        killed.append((process.pid, seconds))
        process.terminated = True
    result = diagnostic.supervise(path, contract['contract_sha256'], grant,
        popen=fake_process(contract, calls, timeout=True), clock=lambda: 0, terminate=terminate)
    assert calls == ['mg-p01'] and killed == [(12345, 5)]
    assert result['cases'][0]['timed_out'] and result['cases'][0]['cleanup_complete']
    assert result['unattempted'] == ['mg-n01', 'mg-r01']
    assert result['retries'] == 0 and not result['cases'][0]['backend_cancellation_verified']


@pytest.mark.parametrize('mode', ['malformed', 'drift'])
def test_partial_results_and_mid_attempt_identity_changes_stop_the_batch(tmp_path, mode):
    path, contract, grant = fixture(tmp_path)
    calls = []
    result = diagnostic.supervise(path, contract['contract_sha256'], grant,
        popen=fake_process(contract, calls, **{mode: True}), clock=lambda: 0)
    assert calls == ['mg-p01'] and result['status'] == 'failed; allowance closed'
    assert result['unattempted'] == ['mg-n01', 'mg-r01']
