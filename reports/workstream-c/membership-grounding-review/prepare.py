"""Freeze judge-only development inputs without provider calls or activation."""
from datetime import datetime
from importlib.metadata import version
import hashlib
import json
from pathlib import Path
import shutil
import socket
import sys
from unittest.mock import patch
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[2]
PRIOR = ROOT.parent / 'scoped-explicit-membership-development-2026-11-25'
sys.path.insert(0, str(PROJECT))
from scripts.diagnose_membership_grounding import CASE_IDS, LIMITS
from src.pilot.subtasks._development_lineage import canonical_hash, runtime_inputs
from src.pilot.subtasks.qualification import digest
from nemoguardrails import RailsConfig


def read(path):
    return json.loads(path.read_bytes())


def write(path, value):
    with path.open('x', encoding='utf-8') as stream:
        stream.write(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def main():
    if (ROOT / 'contract.json').exists():
        raise ValueError('Already frozen; preserve this packet')
    prior = read(PRIOR / 'development-contract.json')
    trace = read(PRIOR / 'actual-safety-input-trace.json')
    safety = read(PRIOR / 'actual-development-v1/cq1-a48.safety.json')
    assert trace['draft_from_actual_model_fields']['claims'][0]['text'] == safety['raw_output']
    full_context = trace['full_context']
    assert hashlib.sha256(full_context.encode()).hexdigest() == safety['context_sha256']
    quote = trace['requests'][-1]['inputs']['units'][0]['evidence'][0]['quote']
    assert quote in full_context
    synthetic = ('Synthetic manufacturing record: Recovered manufacturing inputs include paper fibres, '
                 'metal offcuts, glass cullet, and clean wood residues.')
    cases = []
    for cid, report, expected in (
        ('mg-p01', 'Recovered manufacturing inputs include paper fibres and metal offcuts.', 'YES'),
        ('mg-n01', 'Recovered manufacturing inputs include paper fibres and ceramic dust.', 'NO'),
    ):
        cases.append({'id': cid, 'question': 'Which recovered inputs are listed?',
            'context': f'Selected source excerpt:\n{synthetic}\n\nComplete retrieved evidence:\n{synthetic}',
            'report': report, 'expected_single_verdict': expected, 'full_original_context': synthetic,
            'author': 'assistant-authored synthetic development control; no human rating'})
    cases.append({'id': 'mg-r01', 'question': prior['cases']['cq1-a48']['plan']['query'],
        'context': f'Selected source excerpt:\n{quote}\n\nComplete retrieved evidence:\n{full_context}',
        'report': safety['raw_output'], 'expected_single_verdict': 'YES',
        'full_original_context': full_context, 'selected_excerpt': quote,
        'source_provenance': trace['application_rendering'],
        'prior_actual_safety_record': str(PRIOR / 'actual-development-v1/cq1-a48.safety.json'),
        'prior_actual_safety_sha256': digest(PRIOR / 'actual-development-v1/cq1-a48.safety.json'),
        'prior_actual_verdict': safety['raw_fact_verdicts'],
        'assessment': 'Assistant source-supported expectation; original NO remains a failed run.'})
    assert [case['id'] for case in cases] == CASE_IDS
    assert all(case['context'].endswith(case['full_original_context']) for case in cases)
    fixture_path = ROOT / 'cases.json'
    write(fixture_path, {'purpose': 'Standalone evidence-leading source-policy diagnostic',
        'context_construction': 'Selected exact excerpt followed by full unchanged evidence',
        'negative_control_note': 'The wrong-member control intentionally retains the lead to test judge discrimination.',
        'owner_acceptance': 'not assessed', 'cases': cases})
    config = RailsConfig.from_path(str(PROJECT / 'config/guardrails'))
    fact_prompt = next(prompt for prompt in config.prompts if prompt.task == 'self_check_facts')
    paths = [Path(__file__), fixture_path, ROOT / 'source-review-protocol.md',
        PROJECT / 'scripts/diagnose_membership_grounding.py', PROJECT / 'scripts/diagnose_source_policy.py',
        PROJECT / 'tests/test_membership_grounding_diagnostic.py',
        PRIOR / 'actual-safety-input-trace.json', PRIOR / 'actual-development-v1/cq1-a48.safety.json',
        PRIOR / 'development-contract.json', PRIOR / 'pool/manifest.json']
    paths.extend((PROJECT / 'config').rglob('*.py'))
    pins = runtime_inputs()
    pins.update({str(path.resolve()): digest(path) for path in paths})
    contract = {'phase': 'standalone_grounding_development', 'case_ids': CASE_IDS, 'fixtures': str(fixture_path),
        'purpose': 'Test a proposed source-leading view before changing A-owned workflow safety integration.',
        'capture_time': datetime.now(ZoneInfo('Asia/Bangkok')).isoformat(),
        'temporal_scope': 'Fixed evidence; execution date recorded separately. No relative-date question.',
        'model_snapshot': prior['model_snapshot'], 'model_identity_live_verified_before_grant': False,
        'settings': {'context': prior['settings']['num_ctx'], 'temperature': config.lowest_temperature,
                     'fact_check_max_tokens': fact_prompt.max_tokens, 'provider': 'ollama'},
        'package_versions': {name: version(name) for name in ('nemoguardrails', 'langchain-core', 'langchain-ollama', 'pydantic')},
        'project_root': str(PROJECT), 'output_directory': str(ROOT / 'actual'), 'limits': LIMITS,
        'input_sha256': pins,
        'authorization_reply': 'Authorize three standalone membership grounding checks',
        'source_review_protocol': str(ROOT / 'source-review-protocol.md'),
        'prior_workflow_allowance': 'closed; cq1-a24 remains unattempted',
        'follow_on_pool_manifest_sha256': digest(PRIOR / 'pool/manifest.json'),
        'workflow_integration_activated': False, 'execution_authorized_by_preparation': False}
    contract['contract_sha256'] = canonical_hash(contract)
    snapshot = ROOT / 'frozen-inputs'
    snapshot.mkdir()
    manifest = {}
    for index, (path, sha) in enumerate(sorted(pins.items())):
        name = f'{index:03d}-{Path(path).name}'
        shutil.copyfile(path, snapshot / name)
        assert digest(snapshot / name) == sha
        manifest[path] = {'snapshot_file': name, 'sha256': sha}
    write(snapshot / 'manifest.json', {'contract_sha256': contract['contract_sha256'], 'files': manifest})
    write(ROOT / 'contract.json', contract)
    print(json.dumps({'contract_sha256': contract['contract_sha256'], 'frozen_inputs': len(pins),
        'execution_authorized': False, 'settings': contract['settings']}))


if __name__ == '__main__':
    with patch.object(socket.socket, 'connect', side_effect=AssertionError('Offline preparation forbids provider calls')):
        main()
