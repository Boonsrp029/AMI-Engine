"""Read-only GGUF metadata inventory for A; never a runtime token counter.

Reads the metadata section only, with bounds; does not inspect tensor descriptors
or data, contact a server, instantiate a model or change the Ollama store.
"""
import hashlib
import json
from pathlib import Path
import struct

from src.pilot.subtasks._qwen_judge_identity import DIGEST


class MetadataReader:
    LIMIT = 64 * 1024 * 1024
    FORMATS = {0:'B', 1:'b', 2:'H', 3:'h', 4:'I', 5:'i', 6:'f', 7:'?', 10:'Q', 11:'q', 12:'d'}

    def __init__(self, stream):
        self.stream = stream
        self.hashes = [hashlib.sha256()]

    def read(self, count):
        if count < 0 or count > 4 * 1024 * 1024 or self.stream.tell() + count > self.LIMIT:
            raise ValueError('GGUF metadata read bound exceeded')
        value = self.stream.read(count)
        if len(value) != count:
            raise ValueError('Truncated GGUF metadata')
        for digest in self.hashes:
            digest.update(value)
        return value

    def number(self, fmt):
        return struct.unpack('<' + fmt, self.read(struct.calcsize('<' + fmt)))[0]

    def string(self, capture=True):
        value = self.read(self.number('Q'))
        return value.decode('utf-8') if capture else None

    def value(self, kind, capture=True, depth=0):
        if kind in self.FORMATS:
            return self.number(self.FORMATS[kind])
        if kind == 8:
            return self.string(capture)
        if kind == 9:
            element, count = self.number('I'), self.number('Q')
            if depth or count > 1_000_000 or element == 9:
                raise ValueError('Unsupported or oversized GGUF array')
            for _ in range(count):
                self.value(element, False, depth + 1)
            return {'element_type': element, 'count': count}
        raise ValueError('Unsupported GGUF metadata type')

    def inspect(self):
        if self.read(4) != b'GGUF' or self.number('I') != 3:
            raise ValueError('Expected GGUF v3')
        tensors, count = self.number('Q'), self.number('Q')
        if count > 1000:
            raise ValueError('Too many GGUF metadata entries')
        entries = {}
        seen = set()
        for _ in range(count):
            key, kind = self.string(), self.number('I')
            if key in seen:
                raise ValueError('Duplicate GGUF metadata key')
            seen.add(key)
            start = self.stream.tell()
            digest = hashlib.sha256()
            self.hashes.append(digest)
            value = self.value(kind)
            self.hashes.pop()
            # Keep tokenizer details and architecture, rather than bulky unrelated metadata.
            if key.startswith('tokenizer.') or key in ('general.architecture', 'general.name'):
                entries[key] = {'value': value, 'value_offset': start,
                                'value_bytes': self.stream.tell() - start,
                                'encoded_value_sha256': digest.hexdigest()}
        return {'format': 'GGUF v3', 'tensor_count': tensors, 'metadata_count': count,
                'metadata_end_offset': self.stream.tell(),
                'metadata_section_sha256': self.hashes[0].hexdigest(), 'entries': entries}


def inspect_store(store):
    store = Path(store)
    manifest_path = store/'blobs'/('sha256-' + DIGEST)
    raw = manifest_path.read_bytes()
    if len(raw) > 1_000_000 or hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError('Pinned Qwen manifest mismatch')
    manifest = json.loads(raw)
    models = [item for item in manifest['layers'] if item['mediaType'] == 'application/vnd.ollama.image.model']
    templates = [item for item in manifest['layers'] if item['mediaType'] == 'application/vnd.ollama.image.template']
    if len(models) != 1 or len(templates) != 1:
        raise ValueError('Expected one model and template layer')

    def blob(item):
        digest = item['digest']
        import re
        if not re.fullmatch(r'sha256:[a-f0-9]{64}', digest):
            raise ValueError('Invalid blob digest')
        path = store/'blobs'/digest.replace(':', '-')
        if path.stat().st_size != item['size']:
            raise ValueError('Blob size mismatch')
        return path

    template = blob(templates[0]).read_bytes()
    if len(template) > 1_000_000 or 'sha256:' + hashlib.sha256(template).hexdigest() != templates[0]['digest']:
        raise ValueError('Pinned template mismatch')
    config_item = manifest['config']
    config_path = blob(config_item)
    if config_item['size'] > 1_000_000:
        raise ValueError('Model configuration too large')
    config = config_path.read_bytes()
    if 'sha256:' + hashlib.sha256(config).hexdigest() != config_item['digest']:
        raise ValueError('Pinned runtime configuration mismatch')
    with blob(models[0]).open('rb') as stream:
        metadata = MetadataReader(stream).inspect()
    return {'author': 'assistant-authored offline asset inspection', 'judge_digest': DIGEST,
            'model_layer': models[0], 'model_layer_validation': 'Manifest digest and local file size; weight bytes not rehashed.',
            'template_layer': templates[0], 'template_text': template.decode('utf-8'),
            'runtime_config_layer': config_item, 'runtime_config': json.loads(config),
            'gguf_metadata': metadata, 'server_calls': 0, 'tensor_data_read': False,
            'runtime_counter_implemented': False, 'template_runtime_parity_verified': False}


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--store', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    result = inspect_store(args.store)
    output = Path(args.output)
    with output.open('x', encoding='utf-8') as stream:
        stream.write(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({key: result['gguf_metadata'][key] for key in ('metadata_count', 'metadata_end_offset')}))
