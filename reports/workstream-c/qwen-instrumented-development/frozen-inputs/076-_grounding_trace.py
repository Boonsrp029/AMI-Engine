"""Inactive diagnostic instrumentation at NeMo's fact-check call boundary.

Installing this hook grants no inference permission. It captures the prompt and
options handed to llm_call, not the provider's subsequently serialized HTTP body.
Use only public/synthetic fixtures in an owned, serialized diagnostic process.
"""
from contextlib import contextmanager
from functools import wraps
import inspect
import json
from pathlib import Path


@contextmanager
def capture_fact_check(path, *, action_module, maximum_calls=1):
    if maximum_calls != 1:
        raise ValueError('This diagnostic permits exactly one call boundary')
    namespace = action_module if isinstance(action_module, dict) else vars(action_module)
    original = namespace['llm_call']
    signature = inspect.signature(original)
    with Path(path).open('x', encoding='utf-8') as stream:
        starts = 0

        def save(record):
            stream.write(json.dumps(record, ensure_ascii=False) + '\n')
            stream.flush()

        @wraps(original)
        async def traced(*args, **kwargs):
            nonlocal starts
            if starts >= maximum_calls:
                raise RuntimeError('Fact-check diagnostic call limit reached')
            bound = signature.bind(*args, **kwargs)
            values = bound.arguments
            prompt = values.get('prompt')
            params = values.get('llm_params') or {}
            stop = values.get('stop')
            # Reject unexpected shapes before any call; never serialize clients,
            # credentials or arbitrary object representations into the journal.
            if not isinstance(prompt, str):
                raise ValueError('Expected a fact-check text prompt')
            if not isinstance(params, dict) or set(params) - {'temperature', 'max_tokens'}:
                raise ValueError('Unreviewed fact-check parameter keys')
            if any(type(v) not in (int, float) for v in params.values()):
                raise ValueError('Invalid fact-check parameter values')
            if stop is not None and (not isinstance(stop, list) or any(not isinstance(s, str) for s in stop)):
                raise ValueError('Invalid stop tokens')
            starts += 1
            save({'event': 'request', 'ordinal': starts, 'prompt': prompt,
                  'stop': stop, 'llm_params': params, 'boundary': 'NeMo llm_call; not HTTP wire'})
            try:
                result = await original(*args, **kwargs)
            except BaseException as error:
                save({'event': 'error', 'ordinal': starts, 'error_type': type(error).__name__})
                raise
            usage = getattr(result, 'usage', None)
            save({'event': 'response', 'ordinal': starts,
                  'content': result.content, 'finish_reason': getattr(result, 'finish_reason', None),
                  'usage': {key: getattr(usage, key, None) for key in
                            ('input_tokens', 'output_tokens', 'total_tokens')} if usage else None})
            return result

        namespace['llm_call'] = traced
        try:
            yield
        finally:
            namespace['llm_call'] = original
