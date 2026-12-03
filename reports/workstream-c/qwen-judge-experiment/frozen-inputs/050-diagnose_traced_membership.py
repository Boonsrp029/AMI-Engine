"""Separately granted diagnostic using the existing once-only supervisor."""
import argparse
from contextlib import ExitStack
import json
from pathlib import Path
import subprocess

from scripts import diagnose_membership_grounding as base
from scripts._grounding_trace import capture_fact_check

REPLY = 'Authorize three traced membership grounding checks'


def worker(contract, case):
    from src.utils import guardrails_runner
    original = guardrails_runner.GuardrailsRunner
    trace = Path(contract['output_directory']) / f"trace-{case['id']}.jsonl"
    with ExitStack() as stack:
        def traced_guard(*args, **kwargs):
            guard = original(*args, **kwargs)
            action = guard.rails.runtime.action_dispatcher.get_action('self_check_facts')
            stack.enter_context(capture_fact_check(trace, action_module=action.__globals__))
            return guard
        guardrails_runner.GuardrailsRunner = traced_guard
        try:
            code = base.worker(contract, case)
        finally:
            guardrails_runner.GuardrailsRunner = original
    if not trace.exists():
        return 1
    rows = [json.loads(line) for line in trace.read_text(encoding='utf-8').splitlines()]
    result = json.loads((Path(contract['output_directory']) / f"result-{case['id']}.json").read_text(encoding='utf-8'))
    valid = (len(rows) == 2 and rows[0]['event'] == 'request' and rows[1]['event'] == 'response'
             and rows[0]['prompt'] == result.get('rendered_prompt')
             and rows[0]['llm_params'] == {'temperature': contract['settings']['temperature'],
                                         'max_tokens': contract['settings']['fact_check_max_tokens']}
             and result.get('raw_judge_responses') == [rows[1]['content']])
    base.write_once(Path(contract['output_directory']) / f"trace-assessment-{case['id']}.json",
                    {'trace_valid': valid, 'trace_sha256': base.digest(trace),
                     'boundary': 'NeMo llm_call; provider serialization unobserved'})
    return code if valid else 1


def traced_popen(command, **kwargs):
    if command[1:3] != ['-m', 'scripts.diagnose_membership_grounding']:
        raise ValueError('Unexpected supervisor command')
    return subprocess.Popen([*command[:2], 'scripts.diagnose_traced_membership', *command[3:]], **kwargs)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--contract', required=True, type=Path)
    parser.add_argument('--expected-sha256', required=True)
    parser.add_argument('--grant', type=Path)
    parser.add_argument('--execute', action='store_true')
    parser.add_argument('--worker', choices=base.CASE_IDS, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    contract, cases = base.inspect(args.contract, args.expected_sha256)
    if contract.get('phase') != 'traced_grounding_development' or contract.get('authorization_reply') != REPLY:
        raise ValueError('A new traced diagnostic contract is required')
    if not args.execute and args.worker is None:
        print(json.dumps({'status': 'verified only', 'execution_authorized': False}))
        return 0
    if args.grant is None:
        parser.error('A fresh direct grant is required')
    base.granted(contract, args.grant)
    if args.worker:
        return worker(contract, next(case for case in cases if case['id'] == args.worker))
    summary = base.supervise(args.contract, args.expected_sha256, args.grant, popen=traced_popen)
    print(json.dumps(summary))
    return 0 if summary['status'] == 'passed' else 1


if __name__ == '__main__':
    raise SystemExit(main())
