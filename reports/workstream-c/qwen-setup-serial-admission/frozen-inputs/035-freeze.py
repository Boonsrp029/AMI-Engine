"""Freeze corrected admission only; never create or query a model."""
import json
from pathlib import Path
import shutil
import sys

ROOT=Path(__file__).resolve().parent
PROJECT=ROOT.parents[2]
sys.path.insert(0,str(PROJECT))
from scripts.prepare_qwen_setup import REPLY,LIMITS,inspect,main as verify
from scripts.diagnose_membership_grounding import write_once
from src.pilot.subtasks._development_lineage import canonical_hash
from src.pilot.subtasks.qualification import digest


def main():
    if (ROOT/'setup-contract.json').exists():
        raise FileExistsError('Preserve frozen packet')
    old=ROOT.parent/'qwen-judge-experiment'
    c=json.loads((old/'setup-contract.json').read_text())
    assert canonical_hash(c)==c['contract_sha256']
    assert all(digest(p)==sha for p,sha in c['input_sha256'].items())
    failure=json.loads((old/'setup-launch-failure.json').read_text())
    assert failure['confirmed_state']['model_creation_commands']==0
    assert digest(old/'execute_setup.py')==failure['execution_script_sha256']
    plan=json.loads((old/'setup-plan.json').read_text())
    plan['admission']='One process verifies frozen inputs, claims execution exclusively, writes and closes its exact direct-grant record, and then invokes the pinned setup engine synchronously. No independent grant-writing process is permitted.'
    plan['execution']='Invoke scripts.prepare_qwen_setup once with the frozen identity and exact user reply/reference only after the actual direct grant. Default mode only verifies.'
    write_once(ROOT/'setup-plan.json',plan)
    additions=[Path(__file__),ROOT/'setup-plan.json',PROJECT/'scripts/prepare_qwen_setup.py',
        PROJECT/'tests/test_qwen_setup_admission.py',old/'setup-contract.json',old/'setup-grant.json',
        old/'setup-launch-failure.json',old/'execute_setup.py',old/'setup-offline-final.xml']
    c.update(phase='qwen_setup_serial_admission',authorization_reply=REPLY,limits=LIMITS,
        engine_script=str(old/'execute_setup.py'),plan=str(ROOT/'setup-plan.json'),
        previous_allowance='closed before model creation; grant-file ordering failure preserved')
    c['input_sha256']={**c['input_sha256'],**{str(p.resolve()):digest(p) for p in additions}}
    c['contract_sha256']=canonical_hash(c)
    snapshot=ROOT/'frozen-inputs'
    snapshot.mkdir()
    files={}
    for i,(name,sha) in enumerate(sorted(c['input_sha256'].items())):
        target=f'{i:03d}-{Path(name).name}'
        shutil.copyfile(name,snapshot/target)
        assert digest(snapshot/target)==sha
        files[name]={'snapshot_file':target,'sha256':sha}
    write_once(snapshot/'manifest.json',{'contract_sha256':c['contract_sha256'],'files':files})
    write_once(ROOT/'setup-contract.json',c)
    inspect(ROOT/'setup-contract.json',c['contract_sha256'])
    assert verify(['--contract',str(ROOT/'setup-contract.json'),'--expected-sha256',c['contract_sha256']])==0
    assert not (ROOT/'setup-grant.json').exists() and not (ROOT/'setup-claimed.json').exists()
    write_once(ROOT/'validation.json',{'offline_tests':21,'existing_deprecation_warnings':7,
        'frozen_inputs_verified':len(files),'snapshot_copies_verified':True,
        'default_mode_makes_no_grant_or_claim':True,'prior_engine_and_failure_unchanged':True,
        'actual_model_creation_commands':0,'server_requests':0,'inference_requests':0,
        'goal_complete':False})
    print(json.dumps({'contract_sha256':c['contract_sha256'],'frozen_inputs':len(files),'setup_authorized':False}))


if __name__=='__main__':
    main()
