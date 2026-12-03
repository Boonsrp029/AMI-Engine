"""Read local metadata, bind offline evidence and prepare a setup-only contract."""
import json
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[2]
sys.path.insert(0, str(PROJECT))
from scripts._qwen_judge import inspect_local_base, BASE_DIGEST, TARGET
from scripts.diagnose_short_grounding import inspect
from scripts.diagnose_membership_grounding import write_once
from src.pilot.subtasks._development_lineage import canonical_hash
from src.pilot.subtasks.qualification import digest


def main():
    if (ROOT/'setup-contract.json').exists():
        raise FileExistsError('Preserve this preparation')
    prior = ROOT.parent/'short-grounding-rubric'
    c,_ = inspect(prior/'contract.json','5048e558b30ce53886bfed221b69fffa3388262abbb4593825d2c49112101111')
    findings = json.loads((prior/'findings.json').read_text())
    assert all(digest(prior/p)==sha for p,sha in findings['artifact_sha256'].items())
    metadata = inspect_local_base(Path.home()/'.ollama/models')
    write_once(ROOT/'base-metadata.json',metadata)
    plan = {'purpose':'Prepare one derived bounded-context local judge tag; no inference.',
        'base_tag':'qwen3.5:9b','base_digest':BASE_DIGEST,'target_tag':TARGET,
        'command':['ollama','create',TARGET,'--file',str(ROOT/'Modelfile.candidate')],
        'process_environment':{'OLLAMA_HOST':'http://127.0.0.1:11434'},
        'preconditions':['Explicit setup-only direct grant referencing this frozen contract.',
            'Verify pinned files and CLI version 0.40.19; abort on drift.',
            'Use read-only local tags/show metadata to verify server base digest matches the pinned local base; no generation.',
            'Target must be absent in the local store and server tag inventory. Never overwrite it.',
            'All required base layers must be present in the selected local server; no pull, quantization or download is permitted.'],
        'limits':{'model_create_commands':1,'command_seconds':60,'cleanup_seconds':5,
                  'total_setup_seconds':95,'inference_requests':0,'retries':0},
        'postconditions':['Capture CLI result and metadata; verify target parameters num_ctx 4096, temperature 0.001 and num_predict 32.',
            'Verify selected base model/projector/template layer identities remain those of the pinned base; capture the actual derived tag digest.',
            'Record inherited presence_penalty 1.5, top_k 20 and top_p 0.95 or abort on unexpected inherited parameters.',
            'Any failed or timed-out setup closes its allowance; preserve uncertain state and do not retry or delete a possibly created tag.'],
        'no_automatic_actions':['generation','warmup','model loading/unloading','pull/download','overwrite/delete','application activation','dependency change','commit/push','deployment'],
        'thinking':'reasoning_effort none is set on future judge requests, not inferred from the derived tag. It was verified only with mocked transport here.',
        'future_inference':'After successful separately granted setup and exact derived-identity verification, finish a frozen diagnostic controller and request another explicit inference budget. This setup grant cannot execute any of the seven fixtures.',
        'comparison':'Use the same short rubric and seven source-support development controls as the Llama diagnostic. Model, explicit thinking mode, zero client retries and inherited sampling defaults differ; no model-only causal or statistical superiority claim.',
        'human_review':'No manual scoring needed for setup or plumbing. Owner source adjudication remains necessary for future assessable analyst outputs. Named-model safety/final integration review remains pending before activation.'}
    write_once(ROOT/'setup-plan.json',plan)
    pins = dict(c['input_sha256'])
    additions = [Path(__file__),ROOT/'Modelfile.candidate',ROOT/'base-metadata.json',ROOT/'setup-plan.json',
        ROOT/'offline-final.xml',PROJECT/'scripts/_qwen_judge.py',PROJECT/'tests/test_qwen_judge_preparation.py',
        prior/'findings.json',prior/'judge-strategy-decision.json']
    pins.update({str(p.resolve()):digest(p) for p in additions})
    pins.update(metadata['metadata_file_sha256'])
    contract = {'phase':'qwen_judge_setup_only','authorization_reply':'Authorize local Qwen judge model setup only',
        'input_sha256':pins,'plan':str(ROOT/'setup-plan.json'),'base_digest':BASE_DIGEST,'target':TARGET,
        'limits':plan['limits'],'derived_digest':None,'setup_executed':False,'generation_authorized':False}
    contract['contract_sha256'] = canonical_hash(contract)
    snapshot = ROOT/'frozen-inputs'
    snapshot.mkdir()
    manifest = {}
    for index,(name,sha) in enumerate(sorted(pins.items())):
        target = f'{index:03d}-{Path(name).name}'
        shutil.copyfile(name,snapshot/target)
        assert digest(snapshot/target)==sha
        manifest[name]={'snapshot_file':target,'sha256':sha}
    write_once(snapshot/'manifest.json',{'contract_sha256':contract['contract_sha256'],'files':manifest})
    write_once(ROOT/'setup-contract.json',contract)
    write_once(ROOT/'validation.json',{'offline_passes':30,'existing_nemo_deprecation_warnings':24,
        'frozen_inputs_verified':len(pins),'prior_actual_hashes_verified':True,'active_policy_changed':False,
        'model_created_or_loaded':False,'model_server_requests':0,'actual_generation_requests':0,
        'offline_base_identity_scope':'Selected manifest SHA-256, small metadata hashes and weight-file sizes. Server identity and multi-GB weight bytes not verified.',
        'blocking_setup_prerequisite':'Full derived digest and confirmed 4K settings do not exist until separately authorized setup.',
        'future_quality':'Seven development controls remain unexecuted for Qwen; full workflow and fresh qualification remain separately gated.',
        'goal_complete':False})
    print(json.dumps({'setup_contract_sha256':contract['contract_sha256'],'frozen_inputs':len(pins),
                      'offline_passes':30,'server_requests':0,'model_created':False}))


if __name__ == '__main__':
    main()
