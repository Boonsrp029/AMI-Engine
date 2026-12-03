"""Freeze a new traced diagnostic without model/provider calls."""
from datetime import datetime
import json
from pathlib import Path
import shutil
import sys
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[2]
sys.path.insert(0, str(PROJECT))
from scripts.diagnose_membership_grounding import inspect, write_once
from scripts.diagnose_traced_membership import REPLY
from src.pilot.subtasks._development_lineage import canonical_hash
from src.pilot.subtasks.qualification import digest


def main():
    old = ROOT.parent / 'membership-grounding-review'
    prior, _ = inspect(old/'contract.json', '8daf3a8e6e5c5bebf3018b403776cffef0a762cc40630c1f5f4bddc9b0a79fdd')
    if (ROOT/'contract.json').exists():
        raise FileExistsError('Preserve the frozen packet')
    summary = json.loads((old/'actual/summary.json').read_text())
    assert summary['status'] == 'failed; allowance closed'
    protocol = {'purpose': 'Observe NeMo fact-check prompt/options and response metadata without changing the failed evidence-leading input.',
        'order': ['mg-p01', 'mg-n01', 'mg-r01'], 'expected_verdicts': ['YES', 'NO', 'YES'],
        'stop': 'First technical, identity, tracing, format, verdict, safety or budget failure closes the allowance; preserve all unattempted IDs.',
        'limits': prior['limits'], 'acceptance': 'Existing exact verdict and unchanged-report checks plus one complete matching request/response trace with pinned settings.',
        'source_review': 'Inherited source-review protocol; development controls and consumed retained case only. No source substitutions, retries, tuning or retrospective regrading.',
        'capture_scope': 'NeMo llm_call boundary; not provider HTTP serialization. Preserve null usage/finish reason as unavailable.',
        'exclusions': ['workflow integration', 'twenty-case qualification', 'Ragas', 'hosted inference', 'Databricks', 'approval/export', 'publication', 'deployment'],
        'manual_review': 'No repeated human score needed for a technical failure. Later assessable analyst drafts require owner source/wording adjudication.',
        'future_pool': 'The previous frozen twenty-case pool and thresholds remain unchanged and separately granted.',
        'internal_usage': 'NeMo wrapper ceiling does not establish all provider-internal requests, tokens or monetary cost.'}
    write_once(ROOT/'protocol.json', protocol)
    paths = [PROJECT/'scripts/_grounding_trace.py', PROJECT/'scripts/diagnose_traced_membership.py',
        PROJECT/'tests/test_grounding_trace.py', PROJECT/'tests/test_traced_membership.py',
        old/'traced-worker-offline.xml', old/'findings.json', old/'actual/summary.json',
        old/'offline-failed-input-replay.json', ROOT/'protocol.json', Path(__file__)]
    c = dict(prior)
    c.pop('contract_sha256')
    c.update(phase='traced_grounding_development', purpose=protocol['purpose'],
        capture_time=datetime.now(ZoneInfo('Asia/Bangkok')).isoformat(),
        output_directory=str(ROOT/'actual'), authorization_reply=REPLY,
        previous_contract_sha256=prior['contract_sha256'], previous_allowance_status=summary['status'],
        protocol=str(ROOT/'protocol.json'),
        instrumentation_scope='NeMo call boundary; request serialization remains unobserved')
    c['input_sha256'] = {**prior['input_sha256'], **{str(p.resolve()): digest(p) for p in paths}}
    c['contract_sha256'] = canonical_hash(c)
    snapshot = ROOT/'frozen-inputs'
    snapshot.mkdir()
    manifest = {}
    for index, (name, sha) in enumerate(sorted(c['input_sha256'].items())):
        target = f'{index:03d}-{Path(name).name}'
        shutil.copyfile(name, snapshot/target)
        assert digest(snapshot/target) == sha
        manifest[name] = {'snapshot_file': target, 'sha256': sha}
    write_once(snapshot/'manifest.json', {'contract_sha256': c['contract_sha256'], 'files': manifest})
    write_once(ROOT/'contract.json', c)
    print(json.dumps({'contract_sha256': c['contract_sha256'], 'frozen_inputs': len(manifest), 'execution_authorized': False}))


if __name__ == '__main__':
    main()
