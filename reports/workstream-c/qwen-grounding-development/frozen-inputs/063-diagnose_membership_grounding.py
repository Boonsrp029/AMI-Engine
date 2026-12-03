"""Inspect by default; execute only a separately granted local judge diagnostic.

A grant-shaped file cannot establish human authorization. The operator must
confirm the actual matching user reply before invoking execution.
"""
import argparse
from datetime import datetime
from importlib.metadata import PackageNotFoundError, version
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
from zoneinfo import ZoneInfo

from src.pilot.subtasks._development_lineage import canonical_hash
from src.pilot.subtasks.qualification import digest


CASE_IDS = ['mg-p01', 'mg-n01', 'mg-r01']
LIMITS = {'main_workflow_calls': 0, 'nemo_invocations': 3, 'seconds_per_attempt': 60,
          'cleanup_seconds': 5, 'maximum_wall_seconds': 195, 'retries': 0, 'warmups': 0}


def write_once(path, value):
    with Path(path).open('x', encoding='utf-8') as stream:
        stream.write(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def inspect(contract_path, expected):
    contract = json.loads(Path(contract_path).read_text(encoding='utf-8'))
    if contract.get('contract_sha256') != expected or canonical_hash(contract) != expected:
        raise ValueError('Frozen contract identity changed')
    if contract.get('case_ids') != CASE_IDS or contract.get('limits') != LIMITS:
        raise ValueError('Diagnostic scope or limits changed')
    if any(digest(path) != sha for path, sha in contract['input_sha256'].items()):
        raise ValueError('Frozen input changed')
    try:
        versions_changed = any(version(package) != expected for package, expected in contract.get('package_versions', {}).items())
    except PackageNotFoundError:
        raise ValueError('Diagnostic environment versions changed') from None
    if versions_changed:
        raise ValueError('Diagnostic environment versions changed')
    fixtures = json.loads(Path(contract['fixtures']).read_text(encoding='utf-8'))
    if [case['id'] for case in fixtures['cases']] != CASE_IDS:
        raise ValueError('Fixture order changed')
    if [case['expected_single_verdict'] for case in fixtures['cases']] != ['YES', 'NO', 'YES']:
        raise ValueError('Expected verdicts changed')
    return contract, fixtures['cases']


def granted(contract, grant_path):
    grant = json.loads(Path(grant_path).read_text(encoding='utf-8'))
    if (grant.get('contract_sha256') != contract['contract_sha256']
            or grant.get('case_ids') != CASE_IDS or grant.get('limits') != LIMITS
            or grant.get('human_reply') != contract['authorization_reply']
            or not isinstance(grant.get('authorization_reference'), str)
            or not grant['authorization_reference'].strip()):
        raise ValueError('A new matching direct user grant is required')


def worker(contract, case):
    output = Path(contract['output_directory'])
    marker = json.loads((output / f"started-{case['id']}.json").read_text(encoding='utf-8'))
    if marker.get('contract_sha256') != contract['contract_sha256']:
        raise ValueError('Worker lacks its exact admitted start marker')
    result_path = output / f"result-{case['id']}.json"
    if result_path.exists():
        raise FileExistsError('Worker result already exists')
    write_once(output / f"worker-claimed-{case['id']}.json", {
        'contract_sha256': contract['contract_sha256'], 'worker_pid': os.getpid()})
    from src.pilot._model_identity import verify_model
    from scripts.diagnose_source_policy import worker as source_policy_worker

    try:
        verify_model(contract['model_snapshot'])
        code = source_policy_worker(case, result_path)
        verify_model(contract['model_snapshot'])
        return code
    except Exception as error:
        if not result_path.exists():
            write_once(result_path, {'case_id': case['id'], 'status': 'technical_failure',
                'error_type': type(error).__name__, 'contract_passed': False,
                'guard_invocations': 0, 'internal_tokens': None})
        print(type(error).__name__, file=sys.stderr)
        return 1


def terminate_owned(process, seconds):
    try:
        if os.name == 'nt':
            subprocess.run(['taskkill', '/PID', str(process.pid), '/T', '/F'], timeout=seconds,
                           capture_output=True, check=False)
        else:
            os.killpg(process.pid, signal.SIGKILL)
    finally:
        if process.poll() is None:
            process.kill()


def cleanup(process, terminate, clock):
    deadline = clock() + 5
    try:
        terminate(process, max(0.001, deadline - clock()))
        remaining = deadline - clock()
        if remaining > 0:
            process.wait(timeout=remaining)
    except (OSError, subprocess.SubprocessError):
        return process.poll() is not None
    return process.poll() is not None


def supervise(contract_path, expected, grant_path, *, popen=subprocess.Popen,
              clock=time.monotonic, terminate=terminate_owned):
    batch_start = clock()
    contract, cases = inspect(contract_path, expected)
    granted(contract, grant_path)
    output = Path(contract['output_directory'])
    output.mkdir(parents=True, exist_ok=False)
    write_once(output / 'admission.json', {'contract_sha256': expected,
        'grant_sha256': digest(grant_path), 'case_ids': CASE_IDS,
        'execution_started_at': datetime.now(ZoneInfo('Asia/Bangkok')).isoformat()})
    rows = []
    failure = None
    for case in cases:
        case_start = clock()
        try:
            inspect(contract_path, expected)
        except (OSError, ValueError):
            failure = case['id']
            break
        cid = case['id']
        write_once(output / f'started-{cid}.json', {'case_id': cid, 'contract_sha256': expected})
        command = [sys.executable, '-m', 'scripts.diagnose_membership_grounding',
            '--contract', str(Path(contract_path).resolve()), '--expected-sha256', expected,
            '--grant', str(Path(grant_path).resolve()), '--worker', cid]
        process = None
        row = {'case_id': cid, 'timed_out': False, 'retry_performed': False}
        with (output / f'stdout-{cid}.txt').open('xb') as stdout, (output / f'stderr-{cid}.txt').open('xb') as stderr:
            try:
                remaining = min(60 - (clock() - case_start), 195 - (clock() - batch_start))
                if remaining <= 0:
                    raise subprocess.TimeoutExpired(command, remaining)
                process = popen(command, cwd=contract['project_root'], stdout=stdout, stderr=stderr,
                    start_new_session=os.name != 'nt',
                    creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0)
                remaining = min(60 - (clock() - case_start), 195 - (clock() - batch_start))
                row['returncode'] = process.wait(timeout=max(0, remaining))
            except subprocess.TimeoutExpired:
                row['timed_out'] = True
                if process is not None:
                    row['cleanup_complete'] = cleanup(process, terminate, clock)
                    row['owned_worker_pid'] = process.pid
                row['returncode'] = None
            except Exception as error:
                row['error_type'] = type(error).__name__
                if process is not None and process.poll() is None:
                    row['cleanup_complete'] = cleanup(process, terminate, clock)
                    row['owned_worker_pid'] = process.pid
                row['returncode'] = None
        result_path = output / f'result-{cid}.json'
        observed = {}
        if result_path.exists():
            try:
                observed = json.loads(result_path.read_text(encoding='utf-8'))
            except (OSError, ValueError) as error:
                row['result_error_type'] = type(error).__name__
        row.update(elapsed_seconds=clock() - case_start,
            contract_passed=observed.get('contract_passed') is True,
            result_sha256=digest(result_path) if result_path.exists() else None,
            known_guard_invocations=observed.get('guard_invocations'),
            backend_cancellation_verified=False)
        try:
            inspect(contract_path, expected)
        except (OSError, ValueError):
            row['identity_changed'] = True
        passed = (row['returncode'] == 0 and not row['timed_out'] and row['contract_passed']
            and observed.get('case_id') == cid and observed.get('status') == 'assessed'
            and observed.get('guard_invocations') == 1 and not row.get('identity_changed')
            and row['elapsed_seconds'] <= 65 and clock() - batch_start <= 195)
        rows.append(row)
        write_once(output / f'assessment-{cid}.json', {**row, 'passed': passed})
        if not passed:
            failure = cid
            break
    summary = {'contract_sha256': expected, 'status': 'failed; allowance closed' if failure else 'passed',
        'failure_case': failure,
        'cases': rows, 'unattempted': [case['id'] for case in cases if case['id'] not in {r['case_id'] for r in rows}],
        'main_workflow_calls': 0, 'maximum_nemo_invocation_starts': len(rows),
        'internal_nemo_usage': 'unavailable', 'monetary_cost': 'unmeasured',
        'elapsed_seconds': clock() - batch_start, 'retries': 0, 'warmups': 0,
        'owner_acceptance': 'not assessed', 'production_qualification': False}
    write_once(output / 'summary.json', summary)
    return summary


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--contract', required=True, type=Path)
    parser.add_argument('--expected-sha256', required=True)
    parser.add_argument('--grant', type=Path)
    parser.add_argument('--execute', action='store_true')
    parser.add_argument('--worker', choices=CASE_IDS, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    contract, cases = inspect(args.contract, args.expected_sha256)
    if not args.execute and args.worker is None:
        print(json.dumps({'status': 'verified only', 'execution_authorized': False}))
        return 0
    if args.grant is None:
        parser.error('Execution requires the separately granted frozen allowance')
    if args.worker:
        granted(contract, args.grant)
        return worker(contract, next(case for case in cases if case['id'] == args.worker))
    summary = supervise(args.contract, args.expected_sha256, args.grant)
    print(json.dumps(summary))
    return 0 if summary['status'] == 'passed' else 1


if __name__ == '__main__':
    raise SystemExit(main())
