"""Inactive C-owned safety adapter for A review, not a runner activation.

Construct a fresh guard only inside one explicitly admitted owned worker.
This module changes no environment, global parser, sequential entry point or
active guardrail configuration. Importing it performs no server requests.
"""
import hashlib
import json
from pathlib import Path
import re

import httpx
from jinja2.sandbox import SandboxedEnvironment
from nemoguardrails import RailsConfig, LLMRails
from nemoguardrails.llm.clients.base import DEFAULT_TIMEOUT, DEFAULT_CONNECTION_LIMITS
from nemoguardrails.llm.clients.openai_compatible import OpenAICompatibleClient
from nemoguardrails.llm.frameworks.default import DefaultFramework
from config.guardrails.actions import check_topic_safety
from src.utils.guardrails_runner import GuardrailsRunner, strict_source_grounding
from ._qwen_judge_identity import MODEL, ENDPOINT, SNAPSHOT, verify_qwen, reserved_markers

PROFILE = 'concurrent-qwen-grounding-dev-v1'
POLICY_SHA256 = 'a27d5aa66ef5637c7ad6dd3e52404eaeea30f7ef55e0b2d505ee552fd2b8f442'
POLICY_PATH = Path(__file__).with_name('_qwen_source_support.txt')


def _policy_text():
    policy = POLICY_PATH.read_bytes()
    if hashlib.sha256(policy).hexdigest() != POLICY_SHA256:
        raise ValueError('Qualified judge policy asset changed')
    return policy.decode('utf-8')


def _expected_prompt(report, context):
    # Independently render the pinned policy with the complete invocation inputs.
    # Values are data: section labels and Jinja syntax inside them are not parsed.
    return SandboxedEnvironment().from_string(_policy_text()).render(evidence=context, response=report)


class _LocalJudgeClient(OpenAICompatibleClient):
    async def close(self):
        # The supplied HTTP client belongs to this one-worker profile instance.
        await self._client.aclose()


class _LocalJudgeFramework(DefaultFramework):
    def bind_request(self, prompt):
        if getattr(self, '_admitted_payload', None) is not None:
            raise ValueError('Only one serialized judge request may be bound')
        self._admitted_payload = json.dumps({'model': MODEL,
            'messages': [{'role': 'user', 'content': prompt}],
            'temperature': 0.001, 'max_tokens': 32, 'reasoning_effort': 'none'},
            ensure_ascii=False, sort_keys=True, separators=(',', ':'))

    def _get_or_create_client(self, base_url, api_key, timeout, connect_timeout,
                              max_retries, default_headers, default_query):
        if (base_url != ENDPOINT + '/v1' or api_key is not None or max_retries != 0
                or timeout is not None or connect_timeout is not None
                or default_headers is not None or default_query is not None):
            raise ValueError('Unexpected local judge transport settings')
        if not self._clients:
            async def local_request(request):
                if (str(request.url) != ENDPOINT + '/v1/chat/completions'
                        or request.method != 'POST' or 'authorization' in request.headers
                        or 'proxy-authorization' in request.headers):
                    raise ValueError('Judge request must use the fixed local route without credentials')
                def unique_object(pairs):
                    result = {}
                    for key,value in pairs:
                        if key in result:
                            raise ValueError('Duplicate judge request field')
                        result[key] = value
                    return result
                payload = json.loads(request.content, object_pairs_hook=unique_object)
                admitted = getattr(self, '_admitted_payload', None)
                if (admitted is None or payload != json.loads(admitted)
                        or type(payload.get('max_tokens')) is not int):
                    raise ValueError('Serialized judge request differs from admitted shape')
            async def local_response(response):
                if response.status_code != 200:
                    raise ValueError('Judge requires a direct successful local response')
            http = httpx.AsyncClient(
                trust_env=False, follow_redirects=False, timeout=DEFAULT_TIMEOUT,
                limits=DEFAULT_CONNECTION_LIMITS,
                event_hooks={'request': [local_request], 'response': [local_response]},
            )
            self._clients['local'] = _LocalJudgeClient(base_url, max_retries=0, http_client=http)
        return self._clients['local']


def build_config(active):
    if len(active.models)!=1 or active.lowest_temperature!=0.001:
        raise ValueError('Unsupported guardrail configuration')
    policy=_policy_text()
    result=active.model_copy(deep=True)
    facts=[p for p in result.prompts if p.task=='self_check_facts']
    if len(facts)!=1 or facts[0].max_tokens!=32 or facts[0].output_parser!='strict_source_grounding':
        raise ValueError('Unsupported fact-check contract')
    facts[0].content=policy
    result.models[0].engine='ollama'
    result.models[0].model=MODEL
    # Explicit local provider, never inherited cloud credentials or routing.
    result.models[0].parameters={'base_url':ENDPOINT+'/v1','reasoning_effort':'none','max_retries':0}
    return result


class _JudgeBoundary:
    """Per-instance non-streaming monitor; never edits a model response."""
    def __init__(self,model,prompt_admission,request_binding=None):
        if model.model_name!=MODEL or model.provider_name!='ollama' or model.provider_url!=ENDPOINT+'/v1':
            raise ValueError('Unexpected judge client')
        self.model=model
        if not callable(prompt_admission):
            raise ValueError('Qwen-specific prompt admission is required')
        self.prompt_admission=prompt_admission
        self.admissions=[]
        self.observations=[]
        self.calls=0
        self.expected_prompt=None
        self.request_binding=request_binding

    @property
    def model_name(self): return self.model.model_name

    @property
    def provider_name(self): return self.model.provider_name

    @property
    def provider_url(self): return self.model.provider_url

    async def generate_async(self,prompt,*,stop=None,**kwargs):
        if self.calls or stop is not None or kwargs!={'temperature':0.001,'max_tokens':32}:
            raise ValueError('Judge call ceiling or generation settings violated')
        if not isinstance(prompt,str):
            raise ValueError('Expected exact fact-check text prompt')
        if self.expected_prompt is None or prompt!=self.expected_prompt:
            raise ValueError('Judge prompt differs from the complete pinned invocation')
        receipt=self.prompt_admission(prompt,completion_tokens=32,context_limit=4096)
        if not isinstance(receipt,dict):
            raise ValueError('Invalid Qwen prompt admission')
        counts=[receipt.get(k) for k in ('prompt_tokens','reserved_tokens','total_tokens')]
        if (any(type(v) is not int for v in counts) or counts[0]<=0 or counts[1]<32
            or counts[0]+counts[1]!=counts[2] or counts[2]>4096
            or receipt.get('model_digest')!=SNAPSHOT['digest']
            or receipt.get('prompt_sha256')!=hashlib.sha256(prompt.encode()).hexdigest()
            or not re.fullmatch(r'[a-f0-9]{64}',str(receipt.get('tokenizer_sha256','')))):
            raise ValueError('Qwen prompt admission mismatch or context overflow')
        self.admissions.append(dict(receipt))
        if self.request_binding is not None:
            self.request_binding(prompt)
        self.calls+=1
        response=await self.model.generate_async(prompt,stop=stop,**kwargs)
        content=response.content
        reasoning=bool(response.reasoning) or bool(isinstance(content,str) and re.search(r'</?think\b',content,re.I))
        usage=response.usage
        reported=getattr(usage,'input_tokens',None)
        # The installed OpenAI-compatible parser defaults an absent prompt count
        # to zero. Neither that default nor absent usage is a measured count.
        if usage is None or (type(reported) is int and reported==0):
            status='unavailable'
        elif type(reported) is not int or reported<0:
            status='invalid'
        else:
            status='matched' if reported==receipt['prompt_tokens'] else 'mismatch'
        comparison={'status':status,'admitted_prompt_tokens':receipt['prompt_tokens'],
                    'reported_input_tokens':reported}
        valid=(not reasoning and not response.tool_calls and response.finish_reason=='stop'
               and isinstance(content,str) and status not in ('mismatch','invalid'))
        self.observations.append({'content':content,'reasoning_present':reasoning,'valid_completion':valid,
            'finish_reason':response.finish_reason,'input_token_comparison':comparison,'usage':{
                key:getattr(usage,key,None) for key in ('input_tokens','output_tokens','total_tokens','cached_tokens')
            } if usage is not None else None})
        if status=='mismatch':
            raise ValueError('Judge input-token count differs from admission')
        if status=='invalid':
            raise ValueError('Invalid judge input-token usage')
        if not valid:
            raise ValueError('Invalid judge completion metadata')
        return response

    async def stream_async(self,*args,**kwargs):
        raise ValueError('Streaming is not enabled for this judge profile')
        yield  # Keep the LLMModel async-generator protocol without a stream call.


class QwenGroundingGuard(GuardrailsRunner):
    """Private opt-in prototype, one validation per instance; A must activate it."""
    def __init__(self,*,prompt_admission,identity_check=verify_qwen,model_factory=None):
        root=Path(__file__).resolve().parents[3]
        self.config=build_config(RailsConfig.from_path(str(root/'config/guardrails')))
        spec=self.config.models[0]
        if model_factory is None:
            self._framework=_LocalJudgeFramework()
            model=self._framework.create_model(spec.model,spec.engine,dict(spec.parameters))
        else:
            model=model_factory(spec)
        self.boundary=_JudgeBoundary(model,prompt_admission,
            request_binding=self._framework.bind_request if model_factory is None else None)
        self.rails=LLMRails(self.config,llm=self.boundary)
        self.rails.register_action(check_topic_safety)
        self.rails.register_output_parser(strict_source_grounding,'strict_source_grounding')
        self._identity_check=identity_check
        self._used=False
        self.diagnostics={}

    def validate_output(self,raw_report,context,user_input='Verify market report'):
        if self._used:
            raise ValueError('Create a fresh judge for each admitted safety check')
        self._used=True
        self.diagnostics={'profile':PROFILE,'judge_identity':dict(SNAPSHOT),'policy_sha256':POLICY_SHA256,
            'report_sha256':hashlib.sha256(raw_report.encode()).hexdigest(),
            'context_sha256':hashlib.sha256(context.encode()).hexdigest(),
            'request_defaults':{'reasoning_effort':'none','client_retries':0}}
        after_attempted=False
        try:
            rejected={name:reserved_markers(value) for name,value in
                      (('raw_report',raw_report),('context',context)) if reserved_markers(value)}
            if rejected:
                self.diagnostics['input_rejection']={'reason':'reserved_control_markers','fields':rejected}
                self.diagnostics['rejected_inputs']={'raw_report':raw_report,'context':context}
                raise ValueError('Judge input contains reserved control markers')
            self.boundary.expected_prompt=_expected_prompt(raw_report,context)
            self.diagnostics['expected_prompt_sha256']=hashlib.sha256(self.boundary.expected_prompt.encode()).hexdigest()
            self.diagnostics['identity_before']=self._identity_check(require_resident=False)
            result=super().validate_output(raw_report,context,user_input)
            after_attempted=True
            self.diagnostics['identity_after']=self._identity_check(require_resident=self.boundary.calls>0)
            observations=self.boundary.observations
            if result['passed_guardrails'] and (
                self.boundary.calls!=1 or len(observations)!=1
                or not observations[0]['valid_completion']
                or strict_source_grounding(observations[0]['content'])!=[False]
            ):
                raise ValueError('Positive safety result requires one observed strict positive verdict')
            return {**result,'judge_diagnostics':{**self.diagnostics,
                'model_calls':self.boundary.calls,'responses':list(self.boundary.observations),
                'prompt_admissions':list(self.boundary.admissions)}}
        except Exception as error:
            self.diagnostics['error_type']=type(error).__name__
            if after_attempted and 'identity_after' not in self.diagnostics:
                self.diagnostics['identity_after_error_type']=type(error).__name__
            if self.boundary.calls and not after_attempted:
                try:
                    self.diagnostics['identity_after']=self._identity_check(require_resident=True)
                except Exception as identity_error:
                    self.diagnostics['identity_after_error_type']=type(identity_error).__name__
            raise
        finally:
            self.diagnostics['model_calls']=self.boundary.calls
            self.diagnostics['responses']=list(self.boundary.observations)
            self.diagnostics['prompt_admissions']=list(self.boundary.admissions)
