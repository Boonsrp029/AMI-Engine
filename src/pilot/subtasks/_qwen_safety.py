"""Inactive C-owned safety adapter for A review, not a runner activation.

Construct a fresh guard only inside one explicitly admitted owned worker.
This module changes no environment, global parser, sequential entry point or
active guardrail configuration. Importing it performs no server requests.
"""
import hashlib
from pathlib import Path
import re

from nemoguardrails import RailsConfig, LLMRails
from nemoguardrails.llm.frameworks.default import DefaultFramework
from config.guardrails.actions import check_topic_safety
from src.utils.guardrails_runner import GuardrailsRunner, strict_source_grounding
from ._qwen_judge_identity import MODEL, ENDPOINT, SNAPSHOT, verify_qwen

PROFILE = 'concurrent-qwen-grounding-dev-v1'
POLICY_SHA256 = 'a27d5aa66ef5637c7ad6dd3e52404eaeea30f7ef55e0b2d505ee552fd2b8f442'
POLICY_PATH = Path(__file__).with_name('_qwen_source_support.txt')


def build_config(active):
    if len(active.models)!=1 or active.lowest_temperature!=0.001:
        raise ValueError('Unsupported guardrail configuration')
    policy=POLICY_PATH.read_bytes()
    if hashlib.sha256(policy).hexdigest()!=POLICY_SHA256:
        raise ValueError('Qualified judge policy asset changed')
    result=active.model_copy(deep=True)
    facts=[p for p in result.prompts if p.task=='self_check_facts']
    if len(facts)!=1 or facts[0].max_tokens!=32 or facts[0].output_parser!='strict_source_grounding':
        raise ValueError('Unsupported fact-check contract')
    facts[0].content=policy.decode('utf-8')
    result.models[0].engine='ollama'
    result.models[0].model=MODEL
    # Explicit local provider, never inherited cloud credentials or routing.
    result.models[0].parameters={'base_url':ENDPOINT+'/v1','reasoning_effort':'none','max_retries':0}
    return result


class _JudgeBoundary:
    """Per-instance non-streaming monitor; never edits a model response."""
    def __init__(self,model,prompt_admission):
        if model.model_name!=MODEL or model.provider_name!='ollama' or model.provider_url!=ENDPOINT+'/v1':
            raise ValueError('Unexpected judge client')
        self.model=model
        if not callable(prompt_admission):
            raise ValueError('Qwen-specific prompt admission is required')
        self.prompt_admission=prompt_admission
        self.admissions=[]
        self.observations=[]
        self.calls=0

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
        self.calls+=1
        response=await self.model.generate_async(prompt,stop=stop,**kwargs)
        content=response.content
        reasoning=bool(response.reasoning) or bool(isinstance(content,str) and re.search(r'</?think\b',content,re.I))
        usage=response.usage
        self.observations.append({'content':content,'reasoning_present':reasoning,
            'finish_reason':response.finish_reason,'usage':{
                key:getattr(usage,key,None) for key in ('input_tokens','output_tokens','total_tokens')
            } if usage else None})
        if reasoning or response.tool_calls or response.finish_reason!='stop' or not isinstance(content,str):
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
            self._framework=DefaultFramework()
            model=self._framework.create_model(spec.model,spec.engine,dict(spec.parameters))
        else:
            model=model_factory(spec)
        self.boundary=_JudgeBoundary(model,prompt_admission)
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
        try:
            self.diagnostics['identity_before']=self._identity_check()
            result=super().validate_output(raw_report,context,user_input)
            self.diagnostics['identity_after']=self._identity_check()
            if result['passed_guardrails'] and self.boundary.calls!=1:
                raise ValueError('Positive safety result requires one judge decision')
            return {**result,'judge_diagnostics':{**self.diagnostics,
                'model_calls':self.boundary.calls,'responses':list(self.boundary.observations),
                'prompt_admissions':list(self.boundary.admissions)}}
        except Exception as error:
            self.diagnostics['error_type']=type(error).__name__
            raise
        finally:
            self.diagnostics['model_calls']=self.boundary.calls
            self.diagnostics['responses']=list(self.boundary.observations)
            self.diagnostics['prompt_admissions']=list(self.boundary.admissions)
