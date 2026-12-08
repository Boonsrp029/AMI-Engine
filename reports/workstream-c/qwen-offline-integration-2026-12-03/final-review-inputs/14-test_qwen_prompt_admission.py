"""Synthetic byte vocabulary verifies contracts, not real Qwen tokenization."""
import asyncio
import hashlib
import json

import pytest

from src.pilot.subtasks import _qwen_prompt_admission as counter
from src.pilot.subtasks._qwen_judge_identity import DIGEST, RESERVED_MARKERS


def byte_symbols():
    original=list(range(33,127))+list(range(161,173))+list(range(174,256))
    values=original[:]
    symbols=original[:]
    extra=0
    for value in range(256):
        if value not in original:
            values.append(value)
            symbols.append(256+extra)
            extra+=1
    return {value:chr(symbol) for value,symbol in zip(values,symbols)}


def synthetic_asset():
    symbols=byte_symbols()
    return {'schema':'ami-qwen35-tokenizer-assets-v1','judge_digest':DIGEST,
        'metadata_section_sha256':'b'*64,'tokenizer_model':'gpt2','pre_tokenizer':'qwen35',
        'runtime_config':{'renderer':'qwen3.5'},'add_bos_token':False,
        'tokens':[symbols[i] for i in range(256)]+list(RESERVED_MARKERS),
        'token_types':[1]*256+[3]*len(RESERVED_MARKERS),'merges':[],
        'test_notice':'SYNTHETIC BYTE-ONLY VOCABULARY; NOT REAL QWEN COUNTS'}


def make_counter(tmp_path,asset=None):
    raw=json.dumps(asset or synthetic_asset(),ensure_ascii=False).encode()
    path=tmp_path/'synthetic.json'
    path.write_bytes(raw)
    return counter.QwenPromptAdmission(path,asset_sha256=hashlib.sha256(raw).hexdigest(),metadata_sha256='b'*64)


@pytest.mark.parametrize('prompt',['A fictional station produced 47 MWh.',
    'ข้อมูลสมมติ café e\u0301 ๒๗ MW','First.\r\nSecond.\nLast.',
    'Literal {{ response }} in source text.'])
def test_exact_byte_counts_with_synthetic_nonmerging_vocabulary(tmp_path,prompt):
    admission=make_counter(tmp_path)
    receipt=admission(prompt,completion_tokens=32,context_limit=4096)
    framed=counter.render_single_user_no_think(prompt)
    expected=len(framed.encode())
    for marker in RESERVED_MARKERS:
        expected-=framed.count(marker)*(len(marker.encode())-1)
    assert receipt['prompt_tokens']==expected
    assert receipt['total_tokens']==expected+32
    assert receipt['prompt_sha256']==hashlib.sha256(prompt.encode()).hexdigest()
    assert receipt['framed_prompt_sha256']==hashlib.sha256(framed.encode()).hexdigest()
    assert receipt['model_digest']==DIGEST


def test_full_context_boundary_with_completion_reserve(tmp_path):
    admission=make_counter(tmp_path)
    overhead=admission('',completion_tokens=32,context_limit=4096)['prompt_tokens']
    for total in (4095,4096):
        assert admission('x'*(total-overhead-32),completion_tokens=32,context_limit=4096)['total_tokens']==total
    with pytest.raises(ValueError,match='exceeds context'):
        admission('x'*(4097-overhead-32),completion_tokens=32,context_limit=4096)


@pytest.mark.parametrize('completion,context',[(31,4096),(32,8192),(True,4096),(32,'4096')])
def test_request_shape_and_budget_cannot_drift(tmp_path,completion,context):
    with pytest.raises(ValueError,match='request budget'):
        make_counter(tmp_path)('text',completion_tokens=completion,context_limit=context)


@pytest.mark.parametrize('field,value',[('pre_tokenizer','llama-bpe'),('judge_digest','f'*64),
    ('add_bos_token',True),('metadata_section_sha256','c'*64),('merges',['bad merge arity'])])
def test_asset_semantics_reject_unsupported_or_foreign_data(tmp_path,field,value):
    asset=synthetic_asset()
    asset[field]=value
    with pytest.raises(ValueError):
        make_counter(tmp_path,asset)


def test_asset_hash_tampering_fails_before_tokenizer_construction(tmp_path,monkeypatch):
    path=tmp_path/'modified.json'
    path.write_text('{}')
    monkeypatch.setattr(counter,'build_tokenizer',lambda asset:pytest.fail('Must reject before construction'))
    with pytest.raises(ValueError,match='asset identity'):
        counter.QwenPromptAdmission(path,asset_sha256='a'*64,metadata_sha256='b'*64)


def test_go_whitespace_contract_does_not_use_python_extra_controls():
    assert '\x1cdata\x1c' in counter.render_single_user_no_think('\x1cdata\x1c')
    assert counter.render_single_user_no_think('\u3000data\u3000')==counter.render_single_user_no_think('data')


def test_pre_tokenizer_does_not_apply_extra_unicode_case_folding():
    from tokenizers import Regex, pre_tokenizers
    split=pre_tokenizers.Split(Regex(counter.PATTERN),behavior='isolated')
    assert [part for part,offset in split.pre_tokenize_str("it'ſuffix")]==['it',"'ſuffix"]


@pytest.mark.parametrize('marker',RESERVED_MARKERS)
def test_reserved_control_markers_in_data_are_not_admitted(tmp_path,marker):
    with pytest.raises(ValueError,match='reserved'):
        make_counter(tmp_path)('Literal '+marker+' in source',completion_tokens=32,context_limit=4096)


def test_callback_receipt_passes_inactive_guard_with_fixed_response(tmp_path):
    from src.pilot.launch import configure_event_loop
    from src.pilot.subtasks._qwen_safety import QwenGroundingGuard
    from src.pilot.subtasks._qwen_judge_identity import ENDPOINT, MODEL
    from nemoguardrails.types import LLMResponse
    configure_event_loop()
    loop=asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    calls=[]
    class FixedModel:
        model_name=MODEL
        provider_name='ollama'
        provider_url=ENDPOINT+'/v1'
        async def generate_async(self,prompt,**kwargs):
            calls.append(prompt)
            return LLMResponse(content='YES',finish_reason='stop')
    try:
        guard=QwenGroundingGuard(prompt_admission=make_counter(tmp_path),
            identity_check=lambda **kwargs:{'synthetic':True},model_factory=lambda spec:FixedModel())
        result=guard.validate_output('A fictional station produced 47 MWh.','A fictional station produced 47 MWh.')
        assert result['passed_guardrails'] and len(calls)==1
        receipt=result['judge_diagnostics']['prompt_admissions'][0]
        assert receipt['counter_version']==counter.VERSION and receipt['reserved_tokens']==32
    finally:
        loop.run_until_complete(loop.shutdown_asyncgens())
        loop.close()
