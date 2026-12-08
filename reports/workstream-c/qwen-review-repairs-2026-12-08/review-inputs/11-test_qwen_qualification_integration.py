"""Synthetic contracts/fixed responses only; never contact models or servers."""
import asyncio
from functools import partial
import hashlib
import json
import os
from pathlib import Path
import pickle
from unittest.mock import patch

import pytest

from src.pilot.subtasks import _qwen_qualification as wiring
from src.pilot.subtasks import _qwen_judge_identity as identity
from src.pilot.subtasks._qwen_safety import _expected_prompt
from src.pilot.subtasks._qwen_prompt_admission import render_single_user_no_think
from src.pilot.subtasks.qualification_runner import LocalSafety, execute_development
from test_subtask_qualification_runner import ledger, verify_identity
from test_subtask_generation import FixedTransport


def sha(raw):return hashlib.sha256(raw).hexdigest()


def pins(tmp_path):
    asset=tmp_path/'synthetic-asset.json'
    asset.write_text('SYNTHETIC TEST ASSET, NOT A REAL TOKENIZER')
    proof=tmp_path/'synthetic-runtime-proof.json'
    contract={'judge_identity':dict(identity.SNAPSHOT),'model_parameters':dict(identity.PARAMETERS),
        'policy_sha256':wiring.POLICY_SHA256,'asset_path':str(asset),'asset_sha256':sha(asset.read_bytes()),
        'metadata_sha256':'b'*64,'counter_version':wiring.VERSION,'renderer_reference':wiring.RENDERER_REFERENCE,
        'runtime_parity_path':str(proof),'runtime_parity_sha256':'0'*64}
    evidence={'schema':'ami-qwen-runtime-parity-v1','judge_identity':contract['judge_identity'],
        'asset_sha256':contract['asset_sha256'],'metadata_sha256':contract['metadata_sha256'],
        'counter_version':wiring.VERSION,'renderer_reference':wiring.RENDERER_REFERENCE,
        'native_rendering_verified':True,'native_token_counts_verified':True,'runtime_version':'1.2.3',
        'observations':[{'prompt_sha256':'1'*64,'framed_prompt_sha256':'2'*64,
            'native_framed_prompt_sha256':'2'*64,'counter_prompt_tokens':100,'native_prompt_tokens':100}],
        'notice':'SYNTHETIC TEST REPORT; NO RUNTIME MEASUREMENTS OCCURRED'}
    proof.write_text(json.dumps(evidence),encoding='utf-8')
    contract['runtime_parity_sha256']=sha(proof.read_bytes())
    return contract


class FixedCounter:
    tamper=None
    def __init__(self,path,*,asset_sha256,metadata_sha256):
        if sha(Path(path).read_bytes())!=asset_sha256:raise ValueError('Synthetic asset changed')
        self.asset_sha256=asset_sha256
        self.metadata_sha256=metadata_sha256
    def __call__(self,prompt,**kwargs):
        value={'prompt_tokens':100,'reserved_tokens':32,'total_tokens':132,'model_digest':identity.DIGEST,
            'prompt_sha256':sha(prompt.encode()),'tokenizer_sha256':self.asset_sha256,
            'metadata_section_sha256':self.metadata_sha256,'counter_version':wiring.VERSION,
            'renderer_reference':wiring.RENDERER_REFERENCE,
            'framed_prompt_sha256':sha(render_single_user_no_think(prompt).encode())}
        if self.tamper:value[self.tamper]='f'*64
        return value


class FixedFramework:
    fail=False
    def __init__(self):self.closed=False
    async def aclose(self):
        self.closed=True
        if self.fail:raise OSError('synthetic cleanup failure')


class FixedGuard:
    fail=False
    instances=[]
    def __init__(self,*,prompt_admission,identity_check):
        self.admission=prompt_admission
        assert isinstance(identity_check,partial) and identity_check.keywords['runtime_version']=='1.2.3'
        self.diagnostics={'synthetic':True,'model_calls':0}
        self._framework=FixedFramework()
        self.instances.append(self)
    def validate_output(self,*,raw_report,context,user_input):
        self.inputs={'raw_report':raw_report,'context':context,'user_input':user_input}
        receipt=self.admission(_expected_prompt(raw_report,context),completion_tokens=32,context_limit=4096)
        self.diagnostics.update(model_calls=1,prompt_admissions=[receipt],responses=[{'content':'YES','synthetic':True}])
        if self.fail:raise RuntimeError('synthetic primary guard failure')
        return {'passed_guardrails':True,'validated_report':raw_report,'raw_output':raw_report,
                'guardrail_status':'SYNTHETIC TEST PASS','judge_diagnostics':self.diagnostics}


@pytest.fixture(autouse=True)
def fixed_services(monkeypatch):
    from src.pilot.launch import configure_event_loop
    configure_event_loop()
    loop=asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    FixedGuard.instances=[]
    monkeypatch.setattr(FixedGuard,'fail',False)
    monkeypatch.setattr(FixedFramework,'fail',False)
    monkeypatch.setattr(FixedCounter,'tamper',None)
    monkeypatch.setattr(wiring,'QwenGroundingGuard',FixedGuard)
    monkeypatch.setattr(wiring,'QwenPromptAdmission',FixedCounter)
    yield
    loop.run_until_complete(loop.shutdown_asyncgens())
    loop.close()


def callback(tmp_path,contract=None):
    return LocalSafety('Synthetic question','synthetic-analyst',str(tmp_path),'case',
                       judge_profile=wiring.PROFILE,judge_contract=contract or pins(tmp_path))


def draft_sources():
    return {'claims':[{'text':'Synthetic growth is 7%.','source_ids':['s1']}]}, {'s1':{'content':'Synthetic growth is 7%.'},'s2':{'content':'Additional complete evidence.'}}


@pytest.mark.parametrize('profile,contract',[('unknown',{}),(wiring.PROFILE,None),(None,{})])
def test_unknown_or_incomplete_profile_fails_before_client(profile,contract,tmp_path):
    with pytest.raises(ValueError):
        LocalSafety('q','model',str(tmp_path),'case',judge_profile=profile,judge_contract=contract)
    assert FixedGuard.instances==[]


def test_success_keeps_agent_environment_and_writes_pinned_diagnostics(tmp_path,monkeypatch):
    monkeypatch.setenv('AGENT_LLM_PROVIDER','openai')
    monkeypatch.setenv('AGENT_LLM_MODEL','unrelated-agent')
    before=dict(os.environ)
    safety=callback(tmp_path)
    assert safety(*draft_sources()) is True
    result=json.loads((tmp_path/'case.safety.json').read_text())
    assert result['passed_guardrails'] and result['judge_profile']==wiring.PROFILE
    assert result['judge_diagnostics']['synthetic'] is True
    assert FixedGuard.instances[0].inputs['context']=='Synthetic growth is 7%.\nAdditional complete evidence.'
    assert FixedGuard.instances[0]._framework.closed and dict(os.environ)==before
    before_bytes=(tmp_path/'case.safety.json').read_bytes()
    with pytest.raises(FileExistsError):safety(*draft_sources())
    assert len(FixedGuard.instances)==1 and (tmp_path/'case.safety.json').read_bytes()==before_bytes


@pytest.mark.parametrize('field',['tokenizer_sha256','metadata_section_sha256','counter_version','renderer_reference','framed_prompt_sha256','prompt_sha256'])
def test_receipt_substitution_fails_before_mock_provider(tmp_path,monkeypatch,field):
    monkeypatch.setattr(FixedCounter,'tamper',field)
    with pytest.raises(ValueError,match='provenance'):
        callback(tmp_path)(*draft_sources())
    result=json.loads((tmp_path/'case.safety.json').read_text())
    assert not result['passed_guardrails'] and result['judge_diagnostics']['model_calls']==0
    assert FixedGuard.instances[0]._framework.closed


@pytest.mark.parametrize('primary,cleanup',[(True,False),(False,True),(True,True)])
def test_primary_error_survives_cleanup_and_failure_is_durable(tmp_path,monkeypatch,primary,cleanup):
    monkeypatch.setattr(FixedGuard,'fail',primary)
    monkeypatch.setattr(FixedFramework,'fail',cleanup)
    with pytest.raises(RuntimeError if primary else OSError):
        callback(tmp_path)(*draft_sources())
    result=json.loads((tmp_path/'case.safety.json').read_text())
    assert not result['passed_guardrails'] and result['validated_report']==''
    assert result['judge_diagnostics']['model_calls']==1
    if primary:assert result['failure_type']=='RuntimeError'
    if cleanup:assert result['cleanup_error_type']=='OSError'


@pytest.mark.parametrize('mode',['missing','tampered','unverified','bad_observation'])
def test_native_parity_gate_rejects_before_guard(tmp_path,mode):
    contract=pins(tmp_path)
    proof=Path(contract['runtime_parity_path'])
    if mode=='missing':proof.unlink()
    elif mode=='tampered':proof.write_text('{}')
    else:
        value=json.loads(proof.read_text())
        if mode=='unverified':value['native_rendering_verified']=False
        else:value['observations'][0]['native_prompt_tokens']=101
        proof.write_text(json.dumps(value))
        contract['runtime_parity_sha256']=sha(proof.read_bytes())
    with pytest.raises((ValueError,FileNotFoundError)):
        callback(tmp_path,contract)(*draft_sources())
    assert not FixedGuard.instances
    assert not json.loads((tmp_path/'case.safety.json').read_text())['passed_guardrails']


def test_mutation_and_pickle_binding(tmp_path):
    safety=pickle.loads(pickle.dumps(callback(tmp_path)))
    safety.judge_contract['asset_sha256']='f'*64
    with pytest.raises(ValueError,match='changed after construction'):
        safety(*draft_sources())
    assert FixedGuard.instances==[]


def test_empty_claims_skip_counter_parity_and_guard(tmp_path,monkeypatch):
    monkeypatch.setattr(wiring,'load_parity_evidence',lambda c:pytest.fail('No guard for empty claims'))
    assert callback(tmp_path)({'claims':[]},{}) is False
    assert FixedGuard.instances==[]


def test_frozen_ledger_binding_rejects_unpinned_assets(tmp_path):
    safety=callback(tmp_path)
    frozen={'judge_profile':safety.judge_profile,'judge_contract':safety.judge_contract,
            'model_snapshot':None,'input_sha256':{}}
    with pytest.raises(ValueError,match='missing from frozen inputs'):
        safety.validate_frozen_judge(frozen)


def test_runtime_version_pin_uses_only_mock_metadata(monkeypatch):
    seen=[]
    def metadata(path,model=None):
        seen.append(path)
        if path=='/api/version':return {'version':'1.2.4'}
        pytest.fail('Version mismatch must stop early')
    monkeypatch.setattr(identity,'_metadata',metadata)
    with pytest.raises(ValueError,match='runtime version changed'):
        identity.verify_qwen(runtime_version='1.2.3')
    assert seen==['/api/version']


class SpawnedFixedQwenSafety(LocalSafety):
    """Test-only child-local service doubles; production callback code still runs."""
    def __call__(self,draft,sources):
        from src.pilot.launch import configure_event_loop
        configure_event_loop()
        loop=asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            with patch.object(wiring,'QwenPromptAdmission',FixedCounter), patch.object(wiring,'QwenGroundingGuard',FixedGuard), \
                 patch('src.pilot._model_identity.verify_model',lambda snapshot:None):
                return super().__call__(draft,sources)
        finally:
            loop.run_until_complete(loop.shutdown_asyncgens())
            loop.close()


def bind_test_contract(l,contract):
    l.contract['judge_profile']=wiring.PROFILE
    l.contract['judge_contract']=contract
    l.contract['input_sha256'].update({contract['asset_path']:contract['asset_sha256'],
        contract['runtime_parity_path']:contract['runtime_parity_sha256']})
    encoded={k:v for k,v in l.contract.items() if k!='contract_sha256'}
    l.contract['contract_sha256']=sha(json.dumps(encoded,sort_keys=True,separators=(',',':')).encode())
    l.grant['contract_sha256']=l.contract['contract_sha256']


@pytest.mark.parametrize('missing',[False,True])
def test_opt_in_through_real_owned_runner_with_child_local_mocks(tmp_path,missing):
    l=ledger(tmp_path)
    contract=pins(tmp_path)
    bind_test_contract(l,contract)
    safety=SpawnedFixedQwenSafety(l.contract['cases']['p01']['plan']['query'],'synthetic-analyst',
        str(l.output),'p01',model_snapshot=l.contract['model_snapshot'],
        judge_profile=wiring.PROFILE,judge_contract=contract)
    result=execute_development(l,'p01',FixedTransport(mode='missing' if missing else 'supported'),safety,verify_identity)
    assert result['technical_pass']
    assert result['nemo_invocations']==(0 if missing else 1)
    assert result['main_calls']==(1 if missing else 2)
    assert result['stored_run']['status']=='needs_review'
    assert result['owner_adjudication']=='pending'
    path=l.output/'p01.safety.json'
    if missing:
        assert not path.exists() and result['stored_run']['draft']['claims']==[]
    else:
        saved=json.loads(path.read_text())
        assert saved['passed_guardrails'] and saved['judge_diagnostics']['synthetic']
        assert result['stored_run']['metrics']['composition_provenance']


def test_frozen_profile_mismatch_fails_before_store_or_client(tmp_path):
    l=ledger(tmp_path)
    safety=LocalSafety('q','analyst',str(l.output),'p01',model_snapshot=l.contract['model_snapshot'],
                       judge_profile=wiring.PROFILE,judge_contract=pins(tmp_path))
    with pytest.raises(ValueError,match='execution gate'):
        execute_development(l,'p01',FixedTransport(),safety,verify_identity)
    assert not list(l.output.glob('*.sqlite3')) and not FixedGuard.instances
    result=json.loads((l.output/'p01.result.json').read_text())
    assert not result['technical_pass'] and result['main_calls']==result['nemo_invocations']==0


def test_failure_artifact_write_error_does_not_mask_primary(tmp_path,monkeypatch):
    from src.pilot.subtasks import qualification
    monkeypatch.setattr(FixedGuard,'fail',True)
    def fail(*args):raise OSError('synthetic artifact failure')
    monkeypatch.setattr(qualification,'_write_once',fail)
    with pytest.raises(RuntimeError) as error:
        callback(tmp_path)(*draft_sources())
    assert 'Safety artifact write failed: OSError' in error.value.__notes__


def test_qwen_view_preserves_excerpt_and_all_sources(tmp_path):
    from src.pilot.subtasks.qualification_runner import CAPACITY_EVIDENCE_FIRST
    safety=LocalSafety('What minimum total payload capacity does the guide specify, in kilograms and grams?',
        'analyst',str(tmp_path),'case',evidence_view=CAPACITY_EVIDENCE_FIRST,
        judge_profile=wiring.PROFILE,judge_contract=pins(tmp_path))
    quote='Eligible crates carry at least 3 kilograms (or 3,000 grams) of total payload capacity.'
    draft={'claims':[{'text':'The minimum total payload capacity is 3 kilograms (or 3,000 grams).','source_ids':['s1']}]}
    assert safety(draft,{'s1':{'content':quote},'s2':{'content':'Unrelated complete source.'}})
    assert FixedGuard.instances[0].inputs['context']==f'Selected source excerpt:\n{quote}\n\nComplete retrieved evidence:\n{quote}\nUnrelated complete source.'


@pytest.mark.parametrize('field',['case_id','query','output'])
@pytest.mark.parametrize('qwen',[False,True])
def test_admitted_case_binding_precedes_store_and_identity(tmp_path,monkeypatch,field,qwen):
    from dataclasses import replace
    from src.pilot.subtasks import qualification_runner as runner
    l=ledger(tmp_path)
    contract=pins(tmp_path) if qwen else None
    if qwen:bind_test_contract(l,contract)
    safety=LocalSafety(l.contract['cases']['p01']['plan']['query'],'synthetic-analyst',
        str(l.output),'p01',model_snapshot=l.contract['model_snapshot'],
        judge_profile=wiring.PROFILE if qwen else None,judge_contract=contract)
    wrong={'case_id':'p02','query':'Different question','output':str(tmp_path/'wrong-output')}
    safety=replace(safety,**{field:wrong[field]})
    starts=[]
    def forbidden(*args,**kwargs):
        starts.append(True)
        raise AssertionError('No Store or identity client before binding')
    monkeypatch.setattr(runner,'Store',forbidden)
    with pytest.raises(ValueError,match='execution gate'):
        execute_development(l,'p01',FixedTransport(),safety,forbidden)
    result=json.loads((l.output/'p01.result.json').read_text())
    assert result['failure_type']=='ValueError'
    assert result['main_calls']==result['nemo_invocations']==0
    assert starts==[] and FixedGuard.instances==[]
    assert not list(tmp_path.rglob('*.safety.json'))
    assert not list(tmp_path.rglob('*.sqlite3'))
    assert not (l.output/'p01.review.json').exists()


def test_admitted_case_accepts_equivalent_resolved_directory(tmp_path):
    safety=LocalSafety('Exact question','analyst',str(tmp_path/'child'/'..'),'p01')
    safety.validate_case('p01',tmp_path,'Exact question')


@pytest.mark.parametrize('fields',[
    {'judge_contract':{}}, {'judge_profile':None,'judge_contract':{}},
    {'judge_profile':wiring.PROFILE}, {'judge_profile':wiring.PROFILE,'judge_contract':None},
])
def test_partial_frozen_pair_cannot_use_generic_callback(tmp_path,monkeypatch,fields):
    from src.pilot.subtasks import qualification_runner as runner
    l=ledger(tmp_path)
    l.contract.update(fields)
    encoded={k:v for k,v in l.contract.items() if k!='contract_sha256'}
    l.contract['contract_sha256']=sha(json.dumps(encoded,sort_keys=True,separators=(',',':')).encode())
    l.grant['contract_sha256']=l.contract['contract_sha256']
    calls=[]
    def forbidden(*args,**kwargs):
        calls.append(True)
        raise AssertionError('Malformed pair started execution')
    monkeypatch.setattr(runner,'Store',forbidden)
    with pytest.raises(ValueError,match='execution gate'):
        execute_development(l,'p01',FixedTransport(),forbidden,forbidden)
    result=json.loads((l.output/'p01.result.json').read_text())
    assert result['failure_type']=='ValueError'
    assert result['main_calls']==result['nemo_invocations']==0
    assert calls==[] and FixedGuard.instances==[]
    assert not list(l.output.glob('*.sqlite3'))
