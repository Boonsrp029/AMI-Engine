"""Inspect a frozen candidate by default; inference needs a separate direct grant."""
import argparse
from contextlib import ExitStack
from datetime import datetime, timezone
from importlib.metadata import version
import json
import os
from pathlib import Path
import subprocess
import sys
import time

from scripts.diagnose_membership_grounding import cleanup, terminate_owned, write_once
from src.pilot.subtasks._development_lineage import canonical_hash
from src.pilot.subtasks.qualification import digest

IDS = ['sr-subset', 'sr-unsupported', 'sr-command', 'sr-date', 'sr-measure', 'sr-conflict', 'sr-gap']
VERDICTS = ['YES', 'NO', 'NO', 'NO', 'NO', 'YES', 'YES']
LIMITS = {'nemo_invocations': 7, 'main_workflow_calls': 0, 'seconds_per_attempt': 60,
          'cleanup_seconds': 5, 'maximum_wall_seconds': 455, 'retries': 0, 'warmups': 0}
REPLY = 'Authorize seven short-rubric grounding checks'


def inspect(path, expected):
    c = json.loads(Path(path).read_text(encoding='utf-8'))
    if c.get('contract_sha256') != expected or canonical_hash(c) != expected:
        raise ValueError('Frozen contract changed')
    if (c.get('phase') != 'short_rubric_diagnostic' or c.get('case_ids') != IDS
            or c.get('limits') != LIMITS or c.get('authorization_reply') != REPLY):
        raise ValueError('Scope changed')
    if any(digest(p) != sha for p, sha in c['input_sha256'].items()):
        raise ValueError('Frozen input changed')
    if any(version(p) != v for p, v in c['package_versions'].items()):
        raise ValueError('Environment changed')
    cases = json.loads(Path(c['fixtures']).read_text(encoding='utf-8'))['cases']
    if [v['id'] for v in cases] != IDS or [v['expected'] for v in cases] != VERDICTS:
        raise ValueError('Fixture order or expected verdict changed')
    return c, cases


def grant(c, path):
    g = json.loads(Path(path).read_text(encoding='utf-8'))
    if (g.get('contract_sha256') != c['contract_sha256'] or g.get('case_ids') != IDS
            or g.get('limits') != LIMITS or g.get('human_reply') != REPLY
            or not isinstance(g.get('authorization_reference'), str)
            or not g['authorization_reference'].strip()):
        raise ValueError('A new matching direct user grant is required')


def worker(c, case):
    out = Path(c['output_directory'])
    cid = case['id']
    marker = json.loads((out/f'started-{cid}.json').read_text())
    if marker.get('contract_sha256') != c['contract_sha256']:
        raise ValueError('Worker was not admitted')
    write_once(out/f'claimed-{cid}.json', {'contract_sha256': c['contract_sha256'], 'pid': os.getpid()})
    result_path = out/f'result-{cid}.json'
    if result_path.exists():
        raise FileExistsError('Preserve prior result')
    from src.pilot._model_identity import verify_model
    from src.utils import guardrails_runner as runtime
    from scripts.diagnose_source_policy import worker as policy
    from scripts._grounding_candidate import diagnostic_config
    from scripts._grounding_trace import capture_fact_check
    original = runtime.LLMRails
    trace_path = out/f'trace-{cid}.jsonl'
    try:
        verify_model(c['model_snapshot'])
        with ExitStack() as stack:
            def rails(config):
                candidate = diagnostic_config(config, c['candidate'])
                result = original(candidate)
                action = result.runtime.action_dispatcher.get_action('self_check_facts')
                stack.enter_context(capture_fact_check(trace_path, action_module=action.__globals__))
                return result
            runtime.LLMRails = rails
            try:
                code = policy({'id': cid, 'context': case['evidence'], 'report': case['report'],
                               'expected_single_verdict': case['expected']}, result_path)
            finally:
                runtime.LLMRails = original
        verify_model(c['model_snapshot'])
        rows = [json.loads(line) for line in trace_path.read_text(encoding='utf-8').splitlines()]
        result = json.loads(result_path.read_text(encoding='utf-8'))
        valid = (len(rows) == 2 and rows[0]['event'] == 'request' and rows[1]['event'] == 'response'
                 and rows[0]['prompt'] == result.get('rendered_prompt')
                 and rows[0]['llm_params'] == {'temperature': c['settings']['temperature'],
                                             'max_tokens': c['settings']['fact_check_max_tokens']}
                 and result.get('raw_judge_responses') == [rows[1]['content']])
        write_once(out/f'trace-check-{cid}.json', {'valid': valid, 'sha256': digest(trace_path)})
        return code if valid else 1
    except Exception as error:
        write_once(out/f'worker-error-{cid}.json', {'error_type': type(error).__name__})
        return 1


def supervise(path, expected, grant_path, *, popen=subprocess.Popen, clock=time.monotonic,
              terminate=terminate_owned):
    started = clock()
    c, cases = inspect(path, expected)
    grant(c, grant_path)
    out = Path(c['output_directory'])
    out.mkdir(parents=True, exist_ok=False)
    write_once(out/'admission.json', {'contract_sha256': expected, 'grant_sha256': digest(grant_path),
                                     'execution_started_at': datetime.now(timezone.utc).isoformat()})
    rows, failure = [], None
    for case in cases:
        cid, case_start = case['id'], clock()
        row = {'case_id': cid, 'passed': False, 'timed_out': False}
        process = None
        try:
            inspect(path, expected)
            grant(c, grant_path)
            write_once(out/f'started-{cid}.json', {'contract_sha256': expected})
            command = [sys.executable, '-m', 'scripts.diagnose_short_grounding', '--contract',
                str(Path(path).resolve()), '--expected-sha256', expected,
                '--grant', str(Path(grant_path).resolve()), '--worker', cid]
            with (out/f'stdout-{cid}.txt').open('xb') as stdout, (out/f'stderr-{cid}.txt').open('xb') as stderr:
                remaining = min(60 - (clock() - case_start), 455 - (clock() - started))
                if remaining <= 0:
                    raise subprocess.TimeoutExpired(command, remaining)
                process = popen(command, cwd=c['project_root'], stdout=stdout, stderr=stderr,
                                start_new_session=os.name != 'nt',
                                creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0)
                remaining = min(60 - (clock() - case_start), 455 - (clock() - started))
                row['returncode'] = process.wait(timeout=max(0, remaining))
            result = json.loads((out/f'result-{cid}.json').read_text(encoding='utf-8'))
            trace_check = json.loads((out/f'trace-check-{cid}.json').read_text(encoding='utf-8'))
            inspect(path, expected)
            row['passed'] = (row['returncode'] == 0 and result.get('case_id') == cid
                and result.get('status') == 'assessed' and result.get('contract_passed') is True
                and result.get('guard_invocations') == 1 and trace_check.get('valid') is True
                and trace_check.get('sha256') == digest(out/f'trace-{cid}.jsonl')
                and clock()-case_start <= 65 and clock()-started <= 455)
        except Exception as error:
            row['error_type'] = type(error).__name__
            row['timed_out'] = isinstance(error, subprocess.TimeoutExpired)
            if process is not None and process.poll() is None:
                row['cleanup_complete'] = cleanup(process, terminate, clock)
                row['owned_pid'] = process.pid
                row['backend_cancellation_verified'] = False
        row['elapsed_seconds'] = clock()-case_start
        rows.append(row)
        write_once(out/f'assessment-{cid}.json', row)
        if not row['passed']:
            failure = cid
            break
    summary = {'status': 'failed; allowance closed' if failure else 'passed; allowance closed',
        'failure_case': failure, 'contract_sha256': expected, 'cases': rows,
        'unattempted': [cid for cid in IDS if not (out/f'started-{cid}.json').exists()],
        'maximum_wrapper_starts': len(list(out.glob('claimed-*.json'))),
        'elapsed_seconds': clock()-started, 'main_workflow_calls': 0, 'retries': 0, 'warmups': 0,
        'usage': 'Only captured response metadata is known; internal retries and monetary cost unverified.',
        'owner_acceptance': 'not assessed', 'workflow_activation': False, 'qualification_complete': False}
    write_once(out/'summary.json', summary)
    return summary


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--contract', required=True, type=Path)
    parser.add_argument('--expected-sha256', required=True)
    parser.add_argument('--grant', type=Path)
    parser.add_argument('--execute', action='store_true')
    parser.add_argument('--worker', choices=IDS, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    c, cases = inspect(args.contract, args.expected_sha256)
    if not args.execute and args.worker is None:
        print(json.dumps({'verified': True, 'execution_authorized': False}))
        return 0
    if args.grant is None:
        parser.error('A separate direct grant is required')
    grant(c, args.grant)
    if args.worker:
        return worker(c, next(case for case in cases if case['id'] == args.worker))
    result = supervise(args.contract, args.expected_sha256, args.grant)
    print(json.dumps(result))
    return 0 if result['failure_case'] is None else 1


if __name__ == '__main__':
    raise SystemExit(main())
