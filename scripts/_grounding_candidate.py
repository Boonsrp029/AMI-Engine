"""Inactive, diagnostic-only fact-check rubric substitution; never a provider call."""
from pathlib import Path


def diagnostic_config(active_config, candidate_path):
    candidate = Path(candidate_path).read_text(encoding='utf-8')
    if candidate.count('{{ evidence }}') != 1 or candidate.count('{{ response }}') != 1:
        raise ValueError('Candidate must retain exact evidence and report placeholders')
    result = active_config.model_copy(deep=True)
    targets = [prompt for prompt in result.prompts if prompt.task == 'self_check_facts']
    if len(targets) != 1:
        raise ValueError('Expected exactly one fact-check prompt')
    targets[0].content = candidate
    before, after = active_config.model_dump(), result.model_dump()
    for prompt in after['prompts']:
        if prompt['task'] == 'self_check_facts':
            prompt['content'] = next(p['content'] for p in before['prompts'] if p['task'] == 'self_check_facts')
    if before != after:
        raise ValueError('Only the diagnostic prompt content may change')
    return result
