"""Offline real-flow replay of retained input; no provider or model requests."""
import json
import asyncio
import os
from pathlib import Path
import socket
import sys
import threading

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[2]))
os.environ.update(NEMO_GUARDRAILS_NO_USAGE_STATS='1', LANGCHAIN_TRACING_V2='false',
                  LANGSMITH_TRACING='false', AGENT_LLM_PROVIDER='ollama',
                  AGENT_LLM_MODEL='ami-llama3.1:8b-4k')


def blocked(*args, **kwargs):
    raise AssertionError('Offline replay forbids network access')


from src.pilot.launch import configure_event_loop
configure_event_loop()
# Allow only socket pairs created by Windows event-loop infrastructure.
original_pair, original_connect = socket.socketpair, socket.socket.connect
internal = threading.local()


def socket_pair(*args, **kwargs):
    internal.creating_pair = True
    try:
        return original_pair(*args, **kwargs)
    finally:
        internal.creating_pair = False


def connect(sock, address):
    if getattr(internal, 'creating_pair', False) and address[0] in {'127.0.0.1', '::1'}:
        return original_connect(sock, address)
    return blocked(sock, address)


asyncio.set_event_loop(asyncio.new_event_loop())
socket.socketpair = socket_pair
socket.socket.connect = connect
socket.socket.connect_ex = blocked
socket.create_connection = blocked
from langchain_core.language_models.fake import FakeListLLM
from nemoguardrails.integrations.langchain.llm_adapter import LangChainLLMAdapter
from pydantic import Field
from src.utils import guardrails_runner as module
from src.pilot.subtasks.qualification import digest


class Judge(FakeListLLM):
    prompts: list[str] = Field(default_factory=list)

    async def _acall(self, prompt, **kwargs):
        self.prompts.append(prompt)
        return await super()._acall(prompt, **kwargs)


def main():
    output = ROOT / 'offline-failed-input-replay.json'
    if output.exists():
        raise FileExistsError('Preserve the existing replay')
    case = json.loads((ROOT / 'cases.json').read_text(encoding='utf-8'))['cases'][0]
    actual = json.loads((ROOT / 'actual/result-mg-p01.json').read_text(encoding='utf-8'))
    real_rails = module.LLMRails
    rows = []
    try:
        for verdict in ('YES', 'NO'):
            judge = Judge(responses=[verdict])
            module.LLMRails = lambda config: real_rails(config, llm=LangChainLLMAdapter(judge))
            checked = module.GuardrailsRunner().validate_output(
                case['report'], case['context'], 'Verify this synthetic market report')
            assert len(judge.prompts) == 1
            assert judge.prompts[0] == actual['rendered_prompt']
            assert checked['passed_guardrails'] is (verdict == 'YES')
            assert checked['validated_report'] == (case['report'] if verdict == 'YES' else '')
            rows.append({'fixed_verdict': verdict, 'prompt_equal_to_recorded_rendering': True,
                         'prompt': judge.prompts[0], 'result': checked})
    finally:
        module.LLMRails = real_rails
    record = {'method': 'Real Colang flow with fixed-response adapter and socket connections blocked',
              'case_id': case['id'], 'actual_result_sha256': digest(ROOT / 'actual/result-mg-p01.json'),
              'checks': rows, 'provider_requests': 0, 'actual_generation_retries': 0,
              'harness_note': 'Two initial offline harness failures came from blocking Windows internal event-loop socket pairs; the final harness permits only those pairs and blocks other connections. Neither failure made a provider request.',
              'limitation': 'This reconstructs the flow offline. The original provider wire request and finish reason were not captured; semantic cause of the actual NO remains unknown.'}
    with output.open('x', encoding='utf-8') as stream:
        json.dump(record, stream, ensure_ascii=False, indent=2)
        stream.write('\n')
    print(json.dumps({'offline_replays': len(rows), 'provider_requests': 0,
                      'prompt_parity': True, 'actual_failure_preserved': True}))


if __name__ == '__main__':
    main()
