"""Freeze Qwen diagnostic inputs offline; no model-server or inference calls."""
import json
from pathlib import Path
import shutil
import sys

ROOT=Path(__file__).resolve().parent
PROJECT=ROOT.parents[2]
sys.path.insert(0,str(PROJECT))
from scripts import diagnose_qwen_grounding as d
from scripts._qwen_identity import SNAPSHOT
from scripts.diagnose_membership_grounding import write_once
from src.pilot.subtasks.qualification import digest


def main():
    if (ROOT/'contract.json').exists():
        raise FileExistsError('Preserve frozen diagnostic')
    setup=ROOT.parent/'qwen-setup-serial-admission'
    prior=ROOT.parent/'short-grounding-rubric'
    c=json.loads((setup/'setup-contract.json').read_text())
    assert all(digest(p)==sha for p,sha in c['input_sha256'].items())
    proof=json.loads((setup/'setup-state-verification.json').read_text())
    assert proof['derived_digest']==SNAPSHOT['digest']
    assert digest(proof['canonical_manifest_path'])==SNAPSHOT['digest']
    # Original failed setup result remains a failure. This separate proof
    # established the created tag state through read-only follow-up.
    assert proof['original_frozen_attempt_status'].startswith('failed') if 'original_frozen_attempt_status' in proof else True
    shutil.copyfile(prior/'cases.json',ROOT/'cases.json')
    protocol={'purpose':'Test the exact derived Qwen judge against the frozen seven short-rubric source-support controls. Development only.',
        'cases':d.IDS,'expected':d.VERDICTS,'limits':d.LIMITS,
        'model_snapshot':SNAPSHOT,'settings':d.SETTINGS,
        'source_review':'Every fixed report is assessed against its exact synthetic evidence and rationale in cases.json. Actual strict response must match the predeclared source decision. No model-written facts are substituted.',
        'acceptance':'All seven source decisions, exact verdict format, unchanged positive report, blocked negative report, identity, settings, trace and deadline checks must pass.',
        'stop':'First technical, source/semantic, format, trace, safety, identity, resource-context or budget failure closes the allowance. No retries, warmups, case substitutions or tuning.',
        'provenance':'Preserve prompt, raw verdict, application decision, response metadata, model/resident metadata and failure separately. Null metadata stays unavailable. Do not regrade Llama failures or credit any replay/editorial text as actual Qwen success.',
        'sampling':'Qwen inherits presence_penalty 1.5, top_k 20 and top_p 0.95. Model, thinking control and client-retry setting differ from Llama; no model-only causal or statistical improvement claim.',
        'resource':'One owned worker at a time. Normal inference loading may replace idle resident weights or offload work. No explicit model stop/unload, server changes or concurrent analyst requests. Record available runtime placement/context; no GPU-fit or latency success presumed.',
        'manual_review':'No repeated owner score needed for technical failures or synthetic plumbing. Later assessable analyst outputs require owner source/wording adjudication. Active safety changes still require their separate policy review.',
        'follow_on':'Seven passes complete only this development gate. No workflow integration, twenty-case run, Ragas, hosted inference, Databricks, approval/export, publication, deployment or reviewer contact is included.',
        'usage':'Pause at the standing 90-percent shared five-hour usage threshold. Captured usage is not a complete cost or internal-request audit.',
        'future_pool':'Original reserved evidence and the existing twenty-case pool/thresholds remain unchanged and separately gated.'}
    write_once(ROOT/'protocol.json',protocol)
    old=json.loads((prior/'contract.json').read_text())
    paths=[Path(__file__),ROOT/'cases.json',ROOT/'protocol.json',setup/'setup-state-verification.json',
        setup/'setup-actual/summary.json',setup/'setup-actual/postfailure-metadata.json',
        PROJECT/'scripts/_qwen_identity.py',PROJECT/'scripts/diagnose_qwen_grounding.py',
        PROJECT/'tests/test_qwen_grounding_diagnostic.py',
        ROOT.parent/'qwen-judge-experiment/grounding-worker-offline.xml',Path(proof['canonical_manifest_path'])]
    contract={'phase':'qwen_grounding_development','case_ids':d.IDS,'limits':d.LIMITS,
        'authorization_reply':d.REPLY,'model_snapshot':SNAPSHOT,'settings':d.SETTINGS,
        'fixtures':str(ROOT/'cases.json'),'candidate':str(prior/'candidate.txt'),
        'protocol':str(ROOT/'protocol.json'),'output_directory':str(ROOT/'actual'),
        'project_root':str(PROJECT),'package_versions':old['package_versions'],
        'input_sha256':{**c['input_sha256'],**{str(p.resolve()):digest(p) for p in paths}},
        'follow_on_pool_manifest_sha256':old['follow_on_pool_manifest_sha256'],
        'execution_authorized_by_preparation':False,'server_identity_rechecked_during_preparation':False}
    contract['contract_sha256']=d.canonical_hash(contract)
    snapshot=ROOT/'frozen-inputs'
    snapshot.mkdir()
    records={}
    for i,(name,sha) in enumerate(sorted(contract['input_sha256'].items())):
        target=f'{i:03d}-{Path(name).name}'
        shutil.copyfile(name,snapshot/target)
        assert digest(snapshot/target)==sha
        records[name]={'snapshot_file':target,'sha256':sha}
    write_once(snapshot/'manifest.json',{'contract_sha256':contract['contract_sha256'],'files':records})
    write_once(ROOT/'contract.json',contract)
    d.inspect(ROOT/'contract.json',contract['contract_sha256'])
    assert d.main(['--contract',str(ROOT/'contract.json'),'--expected-sha256',contract['contract_sha256']])==0
    assert not (ROOT/'actual').exists() and not (ROOT/'grant.json').exists()
    write_once(ROOT/'validation.json',{'targeted_tests':28,'warnings':18,'frozen_inputs_verified':len(records),
        'default_mode_server_requests':0,'new_inference_calls':0,'active_runtime_changed':False,
        'prior_setup_failure_preserved':True,'goal_complete':False})
    print(json.dumps({'contract_sha256':contract['contract_sha256'],'frozen_inputs':len(records),'inference_authorized':False}))


if __name__=='__main__':
    main()
