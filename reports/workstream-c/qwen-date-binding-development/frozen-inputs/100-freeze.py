"""Freeze a new timing allowance offline; previous failure remains immutable."""
import json
from pathlib import Path
import shutil
import sys

ROOT=Path(__file__).resolve().parent
PROJECT=ROOT.parents[2]
sys.path.insert(0,str(PROJECT))
from scripts import diagnose_qwen_timing as d
from scripts.diagnose_membership_grounding import write_once


def main():
    if (ROOT/'contract.json').exists():
        raise FileExistsError('Preserve frozen proposal')
    old=ROOT.parent/'qwen-grounding-development'
    c,_=d.prior.inspect(old/'contract.json','cf217b00a9f7fe70393694a343c8583779767c4721a7e815e9cc392b16b7ff90')
    failure=json.loads((old/'findings.json').read_text())
    assert all(d.prior.digest(old/p)==sha for p,sha in failure['artifact_sha256'].items())
    summary=json.loads((old/'actual/summary.json').read_text())
    assert summary['status']=='failed; allowance closed' and summary['cases'][0]['timed_out']
    assert len(summary['unattempted'])==6
    shutil.copyfile(old/'cases.json',ROOT/'cases.json')
    protocol={'purpose':'Determine whether the exact Qwen judge can complete all seven source-support checks, including post-call verification, under an explicitly revised development timing budget.',
        'case_ids':d.IDS,'expected_verdicts':d.VERDICTS,'model_snapshot':d.SNAPSHOT,'settings':d.SETTINGS,
        'limits':d.LIMITS,'prior_limit':{'seconds_per_attempt':60,'maximum_wall_seconds':455},
        'reason':'The retained first response was a correct YES, but final identity/trace checks did not complete before the whole-case deadline. This is a new allowance, not a reinterpretation of that failed run.',
        'changes':['90-second whole-case diagnostic limit and 665-second batch ceiling, subject to a fresh direct grant.',
                   'Flushed stage records for imports, rails construction, each identity metadata endpoint, model call and finalization.',
                   'Whole batch timing begins at the diagnostic entry point, including parent preparation; successful cases receive no cleanup-time grace.'],
        'unchanged':['Seven source fixtures and expected decisions','Qwen tag/digest, 4K context, no-thinking control and sampling settings',
                     '32-token completion cap, strict verdict parser and unchanged positive report requirement',
                     'Model identity before and after the call, six metadata reads, reasoning-output rejection and trace checks',
                     'First-failure stop, one attempt per case, zero retries/warmups, no tuning within batch'],
        'stage_interpretation':'Model-call elapsed time includes client/server waiting and possible cold loading; it is not a direct measurement of server load versus prefill versus decode. Stage writes survive ordinary worker termination, not a proven power-loss durability test.',
        'acceptance':'Every ordered case must pass source/semantic, format, policy, identity, trace, stage completeness and strict time checks before the next begins. Preserve unattempted IDs and partial responses on any failure.',
        'source_review':'Reports and synthetic source rationales remain fixed and assistant-authored. A supported subset need not be exhaustive. Do not count replayed results, fallback or later editorial text as fresh generation.',
        'resources':'Serialize local calls. Normal model loading may replace idle resident weights or offload work. No explicit warmup, stop/unload, download, server changes or concurrent analyst generation. Record model residency/context before and after each case.',
        'latency_boundary':'The longer development diagnostic allowance establishes no release warm-p95 or full-workflow 180-second acceptance. Those release targets and the twenty-case quality thresholds remain unchanged.',
        'human_review':'No repeated scoring required for technical failures. Owner source/wording adjudication remains needed for future assessable analyst drafts. Policy and requested named-model integration review remain separate before activation.',
        'exclusions':['workflow activation','twenty-case qualification','Ragas','hosted inference','Databricks','approval/export','publication','deployment','reviewer contact'],
        'usage':'Pause at the standing 90-percent shared five-hour threshold; captured response usage is incomplete cost/accounting evidence.'}
    write_once(ROOT/'protocol.json',protocol)
    paths=[Path(__file__),ROOT/'protocol.json',ROOT/'cases.json',old/'findings.json',
        old/'timing-offline-final.xml',PROJECT/'scripts/_judge_supervision.py',
        PROJECT/'scripts/diagnose_qwen_timing.py',PROJECT/'tests/test_qwen_timing_diagnostic.py',
        *sorted((old/'actual').glob('*'))]
    contract=dict(c)
    contract.update(phase='qwen_instrumented_development',authorization_reply=d.REPLY,limits=d.LIMITS,
        fixtures=str(ROOT/'cases.json'),protocol=str(ROOT/'protocol.json'),output_directory=str(ROOT/'actual'),
        previous_contract_sha256=c['contract_sha256'],previous_case_gate='failed deadline; preserved unchanged')
    contract['input_sha256']={**c['input_sha256'],**{str(p.resolve()):d.prior.digest(p) for p in paths if p.is_file()}}
    contract['contract_sha256']=d.prior.canonical_hash(contract)
    snapshot=ROOT/'frozen-inputs'
    snapshot.mkdir()
    records={}
    for i,(name,sha) in enumerate(sorted(contract['input_sha256'].items())):
        target=f'{i:03d}-{Path(name).name}'
        shutil.copyfile(name,snapshot/target)
        assert d.prior.digest(snapshot/target)==sha
        records[name]={'snapshot_file':target,'sha256':sha}
    write_once(snapshot/'manifest.json',{'contract_sha256':contract['contract_sha256'],'files':records})
    write_once(ROOT/'contract.json',contract)
    d.inspect(ROOT/'contract.json',contract['contract_sha256'])
    assert d.main(['--contract',str(ROOT/'contract.json'),'--expected-sha256',contract['contract_sha256']])==0
    try:
        d.check_grant(contract,old/'grant.json')
    except ValueError:
        pass
    else:
        raise AssertionError('Old grant unexpectedly accepted')
    assert not (ROOT/'actual').exists() and not (ROOT/'grant.json').exists()
    write_once(ROOT/'validation.json',{'targeted_offline_tests':19,'existing_deprecation_warnings':6,
        'frozen_input_count':len(records),'copied_inputs_verified':True,'old_grant_rejected':True,
        'new_model_calls':0,'model_server_requests':0,'active_application_changed':False,
        'previous_failure_artifacts_verified':True,'full_suite':'not repeated for isolated diagnostic tooling',
        'goal_complete':False})
    print(json.dumps({'contract_sha256':contract['contract_sha256'],'frozen_inputs':len(records),'execution_authorized':False}))


if __name__=='__main__':
    main()
