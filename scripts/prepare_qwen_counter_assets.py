"""Extract pinned local GGUF tokenizer data; offline C preparation only."""
import hashlib
import json
from pathlib import Path

from scripts.audit_qwen_prompt_assets import MetadataReader, inspect_store


class TokenizerReader(MetadataReader):
    def value(self, kind, capture=True, depth=0):
        if kind != 9:
            return super().value(kind, capture, depth)
        element, count = self.number('I'), self.number('Q')
        if depth or count > 1_000_000 or element == 9:
            raise ValueError('Unsupported tokenizer array')
        return {'element_type': element, 'count': count,
                'values': [self.value(element, True, depth+1) for _ in range(count)]}


def prepare(store, output):
    inventory = inspect_store(store)
    blob = Path(store)/'blobs'/inventory['model_layer']['digest'].replace(':', '-')
    with blob.open('rb') as stream:
        extracted = TokenizerReader(stream).inspect()
    if extracted['metadata_section_sha256'] != inventory['gguf_metadata']['metadata_section_sha256']:
        raise ValueError('Metadata changed during extraction')
    entries = extracted['entries']
    asset = {'schema': 'ami-qwen35-tokenizer-assets-v1',
             'judge_digest': inventory['judge_digest'],
             'metadata_section_sha256': extracted['metadata_section_sha256'],
             'model_layer': inventory['model_layer'],
             'runtime_config': inventory['runtime_config'],
             'tokenizer_model': entries['tokenizer.ggml.model']['value'],
             'pre_tokenizer': entries['tokenizer.ggml.pre']['value'],
             'tokens': entries['tokenizer.ggml.tokens']['value']['values'],
             'token_types': entries['tokenizer.ggml.token_type']['value']['values'],
             'merges': entries['tokenizer.ggml.merges']['value']['values'],
             'add_bos_token': entries['tokenizer.ggml.add_bos_token']['value'],
             'chat_template': entries['tokenizer.chat_template']['value'],
             'weight_bytes_rehashed': False, 'runtime_parity_verified': False}
    raw = (json.dumps(asset, ensure_ascii=False, separators=(',', ':'))+'\n').encode('utf-8')
    with Path(output).open('xb') as stream:
        stream.write(raw)
    return {'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw),
            'metadata_section_sha256': asset['metadata_section_sha256']}


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--store', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    print(json.dumps(prepare(args.store,args.output)))
