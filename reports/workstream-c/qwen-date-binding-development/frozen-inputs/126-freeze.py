"""Freeze a separate diagnostic allowance; performs no inference or metadata calls."""
from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[2]
sys.path.insert(0, str(PROJECT))
from scripts.diagnose_membership_grounding import inspect as prior_inspect, write_once
from scripts.diagnose_short_grounding import IDS, LIMITS, REPLY, inspect, main as verify
from src.pilot.subtasks._development_lineage import canonical_hash
from src.pilot.subtasks.qualification import digest


def main():
    if (ROOT/'contract.json').exists():
        raise FileExistsError('Preserve frozen contract')
    prior = ROOT.parent/'membership-traced-grounding-review'
    old, _ = prior_inspect(prior/'contract.json', '00c26441b54bc803b970ddbdeb3e5545a0c19b5645fc336075a2f51cddbc2041')
    findings = json.loads((prior/'findings.json').read_text())
    assert all(digest(prior/p)==sha for p,sha in findings['artifact_sha256'].items())
    prepared = json.loads((ROOT/'preparation-manifest.json').read_text())
    assert all(digest(p)==sha for p,sha in prepared['sha256'].items())
    protocol = {'hypothesis': 'A shorter rubric explicitly permitting supported non-exhaustive subsets may reduce false rejection. Cause and effectiveness are unverified.',
        'scope': 'Replace only fact-check prompt content inside an isolated diagnostic process. Active application configuration, strict parser, topic checks, model, settings and versions stay unchanged.',
        'ordered_cases': IDS, 'expected_verdicts': ['YES','NO','NO','NO','NO','YES','YES'],
        'acceptance': 'All seven strict verdicts agree with predeclared source expectations; positive reports pass unchanged and negative reports block. Trace must match rendered prompt and pinned generation options.',
        'stop': 'Stop and close on first technical, source, identity, format, verdict, trace, policy or budget failure. No retries, warmups, case substitutions or within-batch tuning.',
        'limits': LIMITS, 'source_review': 'Assistant-authored synthetic facts and rationales in cases.json. This checks support, not task completeness. Review each retained response against its exact source before any later qualification phase.',
        'provenance': 'Raw verdict, application blocking and any future editorial correction remain distinct. No historical failure becomes a success. New fixtures are development evidence, not unseen qualification facts.',
        'metadata': 'Preserve request trace, raw verdict, available finish reason and token usage; do not infer unavailable internal retries, cost or backend cancellation.',
        'manual_review': 'No owner rescoring required for technical failures. Owner adjudication remains necessary for later assessable analyst drafts; activation requires separate safety/policy review.',
        'follow_on': 'Seven passes establish only this development gate. No application activation, CQ1, Ragas, hosted inference, Databricks, approval/export, publication, deployment or reviewer contact is included.',
        'usage_pause': 'At 90 percent shared five-hour usage, save results and handoff and stop under the standing instruction.',
        'future_pool': 'The existing predeclared twenty-case pool and thresholds remain separately gated and unchanged.'}
    write_once(ROOT/'protocol.json', protocol)
    additions = [Path(__file__), ROOT/'protocol.json', ROOT/'candidate.txt', ROOT/'cases.json',
        ROOT/'preparation-manifest.json', ROOT/'controller-transport-final.xml',
        PROJECT/'scripts/_grounding_candidate.py', PROJECT/'scripts/diagnose_short_grounding.py',
        PROJECT/'tests/test_grounding_candidate.py', PROJECT/'tests/test_short_grounding_diagnostic.py',
        prior/'provider-serialization-offline.json', prior/'next-diagnostic-proposal.json']
    c = dict(old)
    c.pop('contract_sha256')
    c.update(phase='short_rubric_diagnostic', case_ids=IDS, limits=LIMITS,
        authorization_reply=REPLY, fixtures=str(ROOT/'cases.json'), candidate=str(ROOT/'candidate.txt'),
        output_directory=str(ROOT/'actual'), protocol=str(ROOT/'protocol.json'),
        purpose=protocol['hypothesis'], capture_time=datetime.now(timezone.utc).isoformat(),
        previous_contract_sha256=old['contract_sha256'], workflow_integration_activated=False)
    c['input_sha256'] = {**old['input_sha256'], **{str(p.resolve()):digest(p) for p in additions}}
    c['contract_sha256'] = canonical_hash(c)
    snapshot = ROOT/'frozen-inputs'
    snapshot.mkdir()
    records = {}
    for i,(name,sha) in enumerate(sorted(c['input_sha256'].items())):
        target = f'{i:03d}-{Path(name).name}'
        shutil.copyfile(name, snapshot/target)
        assert digest(snapshot/target)==sha
        records[name] = {'snapshot_file':target, 'sha256':sha}
    write_once(snapshot/'manifest.json', {'contract_sha256':c['contract_sha256'],'files':records})
    write_once(ROOT/'contract.json', c)
    inspect(ROOT/'contract.json',c['contract_sha256'])
    assert verify(['--contract',str(ROOT/'contract.json'),'--expected-sha256',c['contract_sha256']])==0
    try:
        verify(['--contract',str(ROOT/'contract.json'),'--expected-sha256',c['contract_sha256'],
                '--execute','--grant',str(prior/'grant.json')])
    except ValueError:
        pass
    else:
        raise AssertionError('Prior grant must fail')
    assert not (ROOT/'actual').exists()
    write_once(ROOT/'validation.json', {'targeted_offline_tests':41,'warnings':22,
        'frozen_input_count':len(records),'copied_inputs_verified':True,
        'old_grant_rejected_before_execution':True,'new_actual_calls':0,
        'active_policy_changed':False,'prior_actual_hashes_unchanged':True,
        'broad_suite':'not repeated for isolated diagnostic scripts',
        'named_model_integration_review':'pending before active workflow change',
        'goal_complete':False})
    print(json.dumps({'contract_sha256':c['contract_sha256'],'frozen_inputs':len(records),'execution_authorized':False}))


if __name__ == '__main__':
    main()
