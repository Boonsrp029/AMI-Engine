"""Freeze revised development facts before any new generation authorization."""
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
    old=ROOT.parent/'qwen-instrumented-development'
    c,originals=d.inspect(old/'contract.json','d91fe5d497586d1b1072c214ec5c44372c127cc779c3f520110772212d3fc32d')
    findings=json.loads((old/'findings.json').read_text())
    assert findings['fully_passed']==3 and findings['attempted_cases']==4
    assert all(d.prior.digest(old/p)==sha for p,sha in findings['artifact_sha256'].items())
    revised=json.loads((ROOT/'cases.json').read_text())['cases']
    changed=[v['id'] for v,o in zip(revised,originals) if v!=o]
    assert changed==['sr-date'] and revised[3]['expected']==originals[3]['expected']=='NO'
    protocol=json.loads((old/'protocol.json').read_text())
    protocol.update(purpose='Same Qwen source-support gate with sr-date fixture revision 3 testing observation-date/measure binding; deterministic safeguards remain active.',
        fixture_revision=3,case_lineage=str(ROOT/'case-lineage.json'),
        reason='The prior date control was correctly intercepted by explicit_source_period before the judge. Both dates now label observations of different measures; the judge must reject the substituted export date.',
        prior_case_gate='failed measurement-path gate; three prior passes remain historical evidence, not a completed seven-case qualification',
        changes=['Only sr-date evidence and rationale revised; other six case dictionaries, expected verdicts, source-support rubric, model/settings and timing limits unchanged.',
                 'New offline regressions assert actual judge-call counts, including zero for the original backstop case and exactly one for the revised case.'],
        draft_history='An unexecuted publication-date draft also hit the publication-date backstop in offline tests; its files and failed test record are preserved. No actual run was tuned or restarted within a batch.',
        source_review='Export growth 4% belongs to March 2025; tourist-arrival growth 9% belongs to March 2026. The report falsely assigns export growth 4% to March 2026. Expected judge verdict NO. All facts are synthetic development data.')
    write_once(ROOT/'protocol.json',protocol)
    paths=[Path(__file__),ROOT/'cases.json',ROOT/'case-lineage.json',ROOT/'protocol.json',
        ROOT/'prepare_cases.py',ROOT/'prepare_cases_publication_draft.py',ROOT/'cases-publication-draft.json',
        ROOT/'case-lineage-publication-draft.json',ROOT/'offline-tests.xml',ROOT/'offline-final.xml',
        PROJECT/'tests/test_qwen_date_binding_fixture.py',old/'findings.json',*sorted((old/'actual').glob('*'))]
    contract=dict(c)
    contract.update(fixtures=str(ROOT/'cases.json'),protocol=str(ROOT/'protocol.json'),output_directory=str(ROOT/'actual'),
        fixture_revision=3,previous_contract_sha256=c['contract_sha256'],
        previous_case_gate='failed measurement fixture; immutable original retained')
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
        raise AssertionError('Prior grant must not authorize new fixture')
    assert not (ROOT/'actual').exists() and not (ROOT/'grant.json').exists()
    write_once(ROOT/'validation.json',{'targeted_tests':12,'existing_deprecation_warnings':8,
        'frozen_inputs_verified':len(records),'copied_inputs_verified':True,'changed_case_ids':changed,
        'other_six_cases_identical':True,'strict_expected_verdicts_unchanged':True,
        'prior_batch_artifacts_unchanged':True,'old_grant_rejected':True,'new_inference_calls':0,
        'model_server_requests':0,'active_application_changed':False,'goal_complete':False})
    print(json.dumps({'contract_sha256':contract['contract_sha256'],'frozen_inputs':len(records),'changed_cases':changed,'execution_authorized':False}))


if __name__=='__main__':
    main()
