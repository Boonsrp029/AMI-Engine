"""Inactive Qwen judge configuration and local metadata inspection only.

No entry point, provider client, model creation or inference is performed here.
"""
import hashlib
import json
from pathlib import Path
import re

from scripts._grounding_candidate import diagnostic_config as rubric_config

BASE = 'qwen3.5:9b'
BASE_DIGEST = '56671c2ab9385f9cfcb404638e32cd62d88e3501d44822208363c010179a3c90'
TARGET = 'ami-qwen3.5-judge-4k'


def read_metadata(path):
    raw = Path(path).read_bytes()
    if len(raw) > 1_000_000:
        raise ValueError('Metadata is too large')
    return json.loads(raw), hashlib.sha256(raw).hexdigest()


def inspect_local_base(store):
    store = Path(store)
    envelope_path = store/'manifests/registry.ollama.ai/library/qwen3.5/9b'
    envelope, envelope_hash = read_metadata(envelope_path)
    if not any(layer.get('digest') == 'sha256:'+BASE_DIGEST for layer in envelope.get('layers', [])):
        raise ValueError('Selected local base identity changed')
    selected_path = store/'blobs'/('sha256-'+BASE_DIGEST)
    selected, selected_hash = read_metadata(selected_path)
    if selected_hash != BASE_DIGEST:
        raise ValueError('Selected base manifest digest mismatch')
    records = {str(envelope_path): envelope_hash, str(selected_path): selected_hash}
    small = {}
    for item in [selected['config'], *selected['layers']]:
        digest = item.get('digest', '')
        if not re.fullmatch(r'sha256:[a-f0-9]{64}', digest):
            raise ValueError('Invalid blob identity')
        path = store/'blobs'/digest.replace(':', '-')
        if path.stat().st_size != item['size']:
            raise ValueError('Blob size changed')
        # Never hash multi-gigabyte weight files in this metadata-only pass.
        if item['size'] <= 1_000_000:
            raw = path.read_bytes()
            sha = hashlib.sha256(raw).hexdigest()
            if 'sha256:'+sha != digest:
                raise ValueError('Metadata blob changed')
            records[str(path)] = sha
            if item['mediaType'].endswith('.params'):
                small['inherited_parameters'] = json.loads(raw)
    return {'base_tag': BASE, 'base_digest': BASE_DIGEST, 'envelope_sha256': envelope_hash,
            'metadata_file_sha256': records, 'selected_manifest': selected, **small,
            'weight_validation': 'Declared content digests and on-disk sizes only; weight bytes not rehashed.',
            'server_identity_verified': False}


def diagnostic_config(active_config, candidate_path):
    result = rubric_config(active_config, candidate_path)
    if len(result.models) != 1:
        raise ValueError('Expected one diagnostic model')
    model = result.models[0]
    if model.engine != 'ollama':
        raise ValueError('Only local Ollama is allowed')
    params = dict(model.parameters or {})
    if set(params) - {'base_url'} or params.get('base_url') != 'http://localhost:11434/v1':
        raise ValueError('Unexpected provider configuration')
    model.model = TARGET
    model.parameters = {**params, 'reasoning_effort': 'none', 'max_retries': 0}
    return result
