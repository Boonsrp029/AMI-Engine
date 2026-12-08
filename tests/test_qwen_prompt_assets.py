"""Bounded metadata parsing checks; no tensor/model/network access."""
import hashlib
import io
import struct

import pytest
from scripts.audit_qwen_prompt_assets import MetadataReader


def string(value):
    raw = value.encode()
    return struct.pack('<Q', len(raw)) + raw


def fixture_metadata(entries):
    return b'GGUF' + struct.pack('<IQQ', 3, 99, len(entries)) + b''.join(
        string(key) + struct.pack('<I', kind) + value for key,kind,value in entries)


def test_reads_tokenizer_metadata_and_stops_before_tensor_descriptors():
    vocab = struct.pack('<IQ', 8, 2) + string('café') + string('ไทย')
    template = string('{{ messages }}')
    raw = fixture_metadata([('tokenizer.ggml.tokens', 9, vocab), ('tokenizer.chat_template', 8, template)])
    stream = io.BytesIO(raw + b'TENSOR DESCRIPTORS AND DATA MUST NOT BE READ')
    result = MetadataReader(stream).inspect()
    assert stream.tell() == len(raw) == result['metadata_end_offset']
    assert result['metadata_section_sha256'] == hashlib.sha256(raw).hexdigest()
    assert result['entries']['tokenizer.ggml.tokens']['value'] == {'element_type':8,'count':2}
    assert result['entries']['tokenizer.ggml.tokens']['encoded_value_sha256'] == hashlib.sha256(vocab).hexdigest()
    assert result['entries']['tokenizer.chat_template']['value'] == '{{ messages }}'


@pytest.mark.parametrize('raw', [b'GGUF', b'BAD!' + b'\0'*20,
    fixture_metadata([('tokenizer.ggml.tokens', 9, struct.pack('<IQ', 8, 1_000_001))]),
    fixture_metadata([('tokenizer.ggml.tokens', 9, struct.pack('<IQ', 9, 1))]),
    fixture_metadata([('tokenizer.chat_template', 8, struct.pack('<Q', 4*1024*1024+1))])])
def test_malformed_or_unbounded_metadata_fails(raw):
    with pytest.raises(ValueError):
        MetadataReader(io.BytesIO(raw)).inspect()


def test_duplicate_unselected_metadata_keys_are_rejected():
    raw=fixture_metadata([('unselected',4,struct.pack('<I',1)),('unselected',4,struct.pack('<I',2))])
    with pytest.raises(ValueError,match='Duplicate'):
        MetadataReader(io.BytesIO(raw)).inspect()


def test_total_metadata_read_budget_is_enforced():
    reader=MetadataReader(io.BytesIO(b'\0'*30))
    reader.LIMIT=20
    with pytest.raises(ValueError,match='bound'):
        reader.read(21)
