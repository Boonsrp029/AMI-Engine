"""Reconstruct provider serialization with in-memory HTTP responses only."""
import asyncio
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[2]))
os.environ.update(AGENT_LLM_PROVIDER='ollama', AGENT_LLM_MODEL='ami-llama3.1:8b-4k',
                  OLLAMA_BASE_URL='http://localhost:11434', NEMO_GUARDRAILS_NO_USAGE_STATS='1')
import httpx
from nemoguardrails import RailsConfig
from nemoguardrails.llm.clients.openai_compatible import OpenAICompatibleClient
from nemoguardrails.llm.frameworks.default import DefaultFramework
from src.utils.guardrails_runner import GuardrailsRunner
from src.pilot.subtasks.qualification import digest


async def inspect():
    trace_path = ROOT/'actual/trace-mg-p01.jsonl'
    trace = [json.loads(line) for line in trace_path.read_text(encoding='utf-8').splitlines()]
    config = RailsConfig.from_path(str(ROOT.parents[2]/'config/guardrails'))
    shell = object.__new__(GuardrailsRunner)
    shell.config = config
    shell._configure_model()
    spec = config.models[0]
    rows = []
    for verdict in ('YES', 'NO'):
        requests = []
        def respond(request):
            assert str(request.url) == 'http://localhost:11434/v1/chat/completions'
            body = json.loads(request.content)
            assert body == {'model': 'ami-llama3.1:8b-4k',
                'messages': [{'role': 'user', 'content': trace[0]['prompt']}],
                'temperature': 0.001, 'max_tokens': 32}
            requests.append({'method': request.method, 'url': str(request.url), 'body': body,
                             'authorization_present': 'authorization' in request.headers})
            return httpx.Response(200, json={'id': 'mock-only', 'model': spec.model,
                'choices': [{'index': 0, 'message': {'role': 'assistant', 'content': verdict},
                             'finish_reason': 'stop'}],
                'usage': {'prompt_tokens': 294, 'completion_tokens': 2, 'total_tokens': 296}})
        async with httpx.AsyncClient(transport=httpx.MockTransport(respond), trust_env=False) as http:
            framework = DefaultFramework()
            # Keep framework model/parameter resolution; replace only HTTP I/O.
            def client(base_url, api_key, timeout, connect_timeout, max_retries, default_headers, default_query):
                return OpenAICompatibleClient(base_url=base_url, api_key=api_key, http_client=http)
            framework._get_or_create_client = client
            model = framework.create_model(spec.model, spec.engine, dict(spec.parameters or {}))
            response = await model.generate_async(trace[0]['prompt'], stop=trace[0]['stop'], **trace[0]['llm_params'])
            assert len(requests) == 1 and response.content == verdict and response.finish_reason == 'stop'
            rows.append({'fixed_response': verdict, 'requests': requests,
                         'parsed_content': response.content, 'parsed_finish_reason': response.finish_reason})
    return {'method': 'Current RailsConfig/provider framework/OpenAI-compatible model and HTTP client with in-memory MockTransport',
            'trace_sha256': digest(trace_path), 'checks': rows, 'real_network_requests': 0,
            'actual_model_calls': 0, 'result': 'Full prompt survives serialization; YES and NO are returned without polarity inversion.',
            'limitations': ['Offline reconstruction, not recorded original HTTP traffic.',
                           'Server-side template, actual context handling and semantic reasoning remain unverified.',
                           'Mock usage values are fixture metadata, not new measured token consumption.']}


def main():
    output = ROOT/'provider-serialization-offline.json'
    if output.exists():
        raise FileExistsError('Preserve existing inspection')
    result = asyncio.run(inspect())
    with output.open('x', encoding='utf-8') as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
        stream.write('\n')
    print(json.dumps({'mock_serialization_checks': len(result['checks']), 'real_network_requests': 0,
                      'full_prompt_preserved': True, 'polarity_preserved': True}))


if __name__ == '__main__':
    main()
