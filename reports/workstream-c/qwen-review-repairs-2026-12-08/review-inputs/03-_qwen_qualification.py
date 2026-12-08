"""Explicit qualification-only judge wiring; never chooses a profile or grants runs."""
import asyncio
from functools import partial
import hashlib
import json
from pathlib import Path
import re

from . import _qwen_judge_identity as identity
from ._qwen_prompt_admission import QwenPromptAdmission, VERSION, RENDERER_REFERENCE, render_single_user_no_think
from ._qwen_safety import QwenGroundingGuard, PROFILE, POLICY_SHA256


FIELDS = {'judge_identity','model_parameters','policy_sha256','asset_path','asset_sha256',
          'metadata_sha256','counter_version','renderer_reference','runtime_parity_path','runtime_parity_sha256'}


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)


def validate_contract(profile, contract):
    if profile != PROFILE or not isinstance(contract, dict) or set(contract) != FIELDS:
        raise ValueError('Unsupported or incomplete qualification judge contract')
    if (canonical(contract['judge_identity']) != canonical(identity.SNAPSHOT)
            or canonical(contract['model_parameters']) != canonical(identity.PARAMETERS)
            or contract['policy_sha256'] != POLICY_SHA256 or contract['counter_version'] != VERSION
            or contract['renderer_reference'] != RENDERER_REFERENCE):
        raise ValueError('Qualification judge pins differ from implementation')
    for name in ('asset_sha256','metadata_sha256','runtime_parity_sha256'):
        if not isinstance(contract[name],str) or not re.fullmatch(r'[a-f0-9]{64}',contract[name]):
            raise ValueError('Qualification judge hashes required')
    for name in ('asset_path','runtime_parity_path'):
        if not isinstance(contract[name],str) or not contract[name].strip():
            raise ValueError('Qualification judge asset paths required')
    return canonical(contract)


def load_parity_evidence(contract):
    path=Path(contract['runtime_parity_path'])
    if path.stat().st_size > 1_000_000:
        raise ValueError('Runtime parity evidence too large')
    raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=contract['runtime_parity_sha256']:
        raise ValueError('Runtime parity evidence identity changed')
    value=json.loads(raw)
    expected={'schema':'ami-qwen-runtime-parity-v1','judge_identity':contract['judge_identity'],
              'asset_sha256':contract['asset_sha256'],'metadata_sha256':contract['metadata_sha256'],
              'counter_version':contract['counter_version'],'renderer_reference':contract['renderer_reference']}
    if (any(canonical(value.get(k))!=canonical(v) for k,v in expected.items())
            or value.get('native_rendering_verified') is not True
            or value.get('native_token_counts_verified') is not True
            or not isinstance(value.get('runtime_version'),str)
            or not re.fullmatch(r'\d+\.\d+\.\d+(?:[-+][A-Za-z0-9.-]+)?',value['runtime_version'])):
        raise ValueError('Missing matching native runtime parity evidence')
    observations=value.get('observations')
    if not isinstance(observations,list) or not observations:
        raise ValueError('Runtime parity observations required')
    for row in observations:
        if (not isinstance(row,dict)
                or any(not re.fullmatch(r'[a-f0-9]{64}',str(row.get(k,'')))
                       for k in ('prompt_sha256','framed_prompt_sha256','native_framed_prompt_sha256'))
                or row['framed_prompt_sha256']!=row['native_framed_prompt_sha256']
                or type(row.get('counter_prompt_tokens')) is not int
                or type(row.get('native_prompt_tokens')) is not int
                or not 0 < row['counter_prompt_tokens'] <= 4064
                or row['counter_prompt_tokens']!=row['native_prompt_tokens']):
            raise ValueError('Runtime parity observation mismatch')
    # A hash-pinned report is evidence input, not an authorization or independent
    # proof that its measurements occurred. The operator must qualify its origin.
    return value


class PinnedAdmission:
    def __init__(self, counter, contract):
        self.counter=counter
        self.contract=json.loads(canonical(contract))

    def __call__(self,prompt,**kwargs):
        receipt=self.counter(prompt,**kwargs)
        expected={'model_digest':identity.DIGEST,'tokenizer_sha256':self.contract['asset_sha256'],
                  'metadata_section_sha256':self.contract['metadata_sha256'],
                  'counter_version':self.contract['counter_version'],
                  'renderer_reference':self.contract['renderer_reference'],
                  'prompt_sha256':hashlib.sha256(prompt.encode()).hexdigest(),
                  'framed_prompt_sha256':hashlib.sha256(render_single_user_no_think(prompt).encode()).hexdigest()}
        if not isinstance(receipt,dict) or any(receipt.get(k)!=v for k,v in expected.items()):
            raise ValueError('Qualification judge admission provenance changed')
        return receipt


def run_qwen_safety(safety,draft,sources):
    from src.pilot._model_identity import verify_model
    from .qualification import _write_once
    from .qualification_runner import _safety_excerpt, POWER_EVIDENCE_FIRST

    if validate_contract(safety.judge_profile,safety.judge_contract)!=safety._judge_contract_json:
        raise ValueError('Qualification judge contract changed after construction')
    contract=json.loads(safety._judge_contract_json)
    output=Path(safety.output)/(safety.case_id+'.safety.json')
    if output.exists():
        raise FileExistsError('Safety artifact already exists')
    report='\n'.join(c['text'] for c in draft['claims'])
    context='\n'.join(source['content'] for source in sources.values())
    excerpt=(_safety_excerpt(safety.query,draft,sources,include_power=safety.evidence_view==POWER_EVIDENCE_FIRST)
             if safety.evidence_view is not None else None)
    if excerpt is not None:
        context=f"Selected source excerpt:\n{excerpt['text']}\n\nComplete retrieved evidence:\n{context}"
    record={'passed_guardrails':False,'judge_profile':safety.judge_profile,
            'judge_contract_sha256':hashlib.sha256(safety._judge_contract_json.encode()).hexdigest(),
            'draft_sha256':hashlib.sha256(canonical(draft).encode()).hexdigest(),
            'report_sha256':hashlib.sha256(report.encode()).hexdigest(),
            'context_sha256':hashlib.sha256(context.encode()).hexdigest(),
            'evidence_view':safety.evidence_view,'leading_excerpt':excerpt}
    guard=None
    primary=None
    try:
        if not draft['claims']:
            record.update(guardrail_status='empty_claims',blocking_rail='source_evidence')
        else:
            parity=load_parity_evidence(contract)
            counter=QwenPromptAdmission(contract['asset_path'],asset_sha256=contract['asset_sha256'],
                                        metadata_sha256=contract['metadata_sha256'])
            if safety.model_snapshot is not None:
                verify_model(safety.model_snapshot)
            guard=QwenGroundingGuard(prompt_admission=PinnedAdmission(counter,contract),
                identity_check=partial(identity.verify_qwen,runtime_version=parity['runtime_version']))
            result=guard.validate_output(raw_report=report,context=context,user_input=safety.query)
            if safety.model_snapshot is not None:
                verify_model(safety.model_snapshot)
            record.update(result)
    except Exception as error:
        primary=(error,error.__traceback__)
        record.update(passed_guardrails=False,validated_report='',failure_type=type(error).__name__)
    finally:
        if guard is not None:
            record['judge_diagnostics']=guard.diagnostics
            framework=getattr(guard,'_framework',None)
            if framework is not None:
                try:
                    asyncio.get_event_loop().run_until_complete(framework.aclose())
                except Exception as error:
                    record.update(passed_guardrails=False,validated_report='',cleanup_error_type=type(error).__name__)
                    if primary is None:primary=(error,error.__traceback__)
        try:
            _write_once(output,record)
        except Exception as artifact_error:
            if primary is None:raise
            primary[0].add_note('Safety artifact write failed: '+type(artifact_error).__name__)
        if primary is not None:
            raise primary[0].with_traceback(primary[1])
    return record.get('passed_guardrails') is True
