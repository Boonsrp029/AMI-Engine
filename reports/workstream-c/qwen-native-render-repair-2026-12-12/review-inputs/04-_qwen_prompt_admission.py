"""Inactive C callback prototype; no server/model access or runner activation.

Asset identity and renderer assumptions must be pinned by A. Offline equivalence
is not proof of parity with the installed Ollama server. Keep that gate explicit.
"""
import hashlib
import json
from pathlib import Path
import re

from tokenizers import AddedToken, Regex, Tokenizer, models, pre_tokenizers

from ._qwen_judge_identity import DIGEST, RESERVED_MARKERS, reserved_markers


VERSION = 'qwen35-single-user-no-tools-no-think-v2'
RENDERER_REFERENCE = 'ollama/v0.40.19/qwen3.5'
# Qwen35 includes combining marks and splits numbers singly. This is not Llama3.
# Reference: llama.cpp/src/llama-vocab.cpp, LLAMA_VOCAB_PRE_TYPE_QWEN35.
PATTERN = r"(?:'[sS]|'[tT]|'[rR][eE]|'[vV][eE]|'[mM]|'[lL][lL]|'[dD])|[^\r\n\p{L}\p{N}]?[\p{L}\p{M}]+|\p{N}| ?[^\s\p{L}\p{M}\p{N}]+[\r\n]*|\s*[\r\n]+|\s+(?!\S)|\s+"
# Go strings.TrimSpace differs from Python strip for U+001C..U+001F.
GO_SPACE = '\t\n\v\f\r \u0085\u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000'


def render_single_user_no_think(prompt):
    if not isinstance(prompt, str):
        raise ValueError('Expected text-only single-user judge prompt')
    if reserved_markers(prompt):
        raise ValueError('Judge data contains reserved control markers')
    return ('<|im_start|>user\n'+prompt.strip(GO_SPACE)
            +'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n')


def build_tokenizer(asset):
    if (asset.get('schema') != 'ami-qwen35-tokenizer-assets-v1'
            or asset.get('judge_digest') != DIGEST or asset.get('tokenizer_model') != 'gpt2'
            or asset.get('pre_tokenizer') != 'qwen35' or asset.get('add_bos_token') is not False
            or asset.get('runtime_config', {}).get('renderer') != 'qwen3.5'):
        raise ValueError('Unsupported Qwen tokenizer/renderer asset')
    tokens, kinds, merges = asset['tokens'], asset['token_types'], asset['merges']
    if (not isinstance(tokens, list) or not tokens or len(tokens) != len(kinds)
            or not all(isinstance(t, str) and t for t in tokens)
            or len(set(tokens)) != len(tokens)
            or any(type(k) is not int or k not in {1,3,4,5} for k in kinds)):
        raise ValueError('Malformed Qwen vocabulary')
    # UNUSED entries are not ordinary BPE words or special-token matches.
    vocab = {token: i for i,(token,kind) in enumerate(zip(tokens,kinds)) if kind != 5}
    if {token for token,kind in zip(tokens,kinds) if kind in {3,4}} != set(RESERVED_MARKERS):
        raise ValueError('Unexpected Qwen reserved special-token set')
    if not isinstance(merges,list) or not all(isinstance(pair,str) for pair in merges):
        raise ValueError('Malformed Qwen merge table')
    pairs = [tuple(pair.split(' ')) for pair in merges]
    if any(len(pair) != 2 or not all(part in vocab for part in pair) for pair in pairs):
        raise ValueError('Malformed Qwen merge table')
    tokenizer = Tokenizer(models.BPE(vocab=vocab, merges=pairs))
    tokenizer.pre_tokenizer = pre_tokenizers.Sequence([
        pre_tokenizers.Split(Regex(PATTERN), behavior='isolated'),
        pre_tokenizers.ByteLevel(add_prefix_space=False, use_regex=False),
    ])
    tokenizer.add_special_tokens([AddedToken(token, normalized=False, special=True)
        for token,kind in zip(tokens,kinds) if kind in {3,4}])
    return tokenizer


class QwenPromptAdmission:
    """One fixed request shape; caller owns asset provenance and runtime parity."""
    def __init__(self, asset_path, *, asset_sha256, metadata_sha256):
        if not all(re.fullmatch(r'[a-f0-9]{64}', str(s)) for s in (asset_sha256,metadata_sha256)):
            raise ValueError('Pinned Qwen asset hashes required')
        path = Path(asset_path)
        if path.stat().st_size > 32*1024*1024:
            raise ValueError('Qwen tokenizer asset exceeds size bound')
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != asset_sha256:
            raise ValueError('Qwen tokenizer asset identity changed')
        asset = json.loads(raw)
        if asset.get('metadata_section_sha256') != metadata_sha256:
            raise ValueError('Qwen metadata identity changed')
        self.tokenizer = build_tokenizer(asset)
        self.asset_sha256 = asset_sha256
        self.metadata_sha256 = metadata_sha256

    def __call__(self, prompt, *, completion_tokens, context_limit):
        if (type(completion_tokens) is not int or completion_tokens != 32
                or type(context_limit) is not int or context_limit != 4096):
            raise ValueError('Unsupported Qwen request budget')
        framed = render_single_user_no_think(prompt)
        count = len(self.tokenizer.encode(framed, add_special_tokens=False).ids)
        if count + completion_tokens > context_limit:
            raise ValueError('Complete Qwen judge prompt exceeds context budget')
        return {'prompt_tokens':count, 'reserved_tokens':completion_tokens,
                'total_tokens':count+completion_tokens, 'model_digest':DIGEST,
                'prompt_sha256':hashlib.sha256(prompt.encode()).hexdigest(),
                'tokenizer_sha256':self.asset_sha256,
                'metadata_section_sha256':self.metadata_sha256,
                'framed_prompt_sha256':hashlib.sha256(framed.encode()).hexdigest(),
                'counter_version':VERSION, 'renderer_reference':RENDERER_REFERENCE}
