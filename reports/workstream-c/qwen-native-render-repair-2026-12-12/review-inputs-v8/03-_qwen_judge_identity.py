"""Identity checks for the inactive Qwen safety profile; never inference.

Kept in src so an eventual owned-worker integration does not import diagnostic
scripts or reports. The historical diagnostic implementation remains immutable.
"""
import json
from urllib.request import Request, build_opener, ProxyHandler, HTTPRedirectHandler

MODEL = 'ami-qwen3.5-judge-4k'
DIGEST = '90984e5da191d8978ca235a3125ca6a0dddb4bbe1d14a008a3939cb60c092be4'
ENDPOINT = 'http://localhost:11434'
SNAPSHOT = {'provider':'ollama','model':MODEL,'digest':DIGEST,'endpoint':ENDPOINT}
PARAMETERS = {'num_ctx':4096,'num_predict':32,'temperature':0.001,
              'presence_penalty':1.5,'top_k':20,'top_p':0.95}
RESERVED_MARKERS = (
    '<|endoftext|>', '<|im_start|>', '<|im_end|>', '<|object_ref_start|>', '<|object_ref_end|>',
    '<|box_start|>', '<|box_end|>', '<|quad_start|>', '<|quad_end|>', '<|vision_start|>',
    '<|vision_end|>', '<|vision_pad|>', '<|image_pad|>', '<|video_pad|>', '<tool_call>',
    '</tool_call>', '<|fim_prefix|>', '<|fim_middle|>', '<|fim_suffix|>', '<|fim_pad|>',
    '<|repo_name|>', '<|file_sep|>', '<tool_response>', '</tool_response>', '<think>',
    '</think>', '<|audio_start|>', '<|audio_end|>', '<tts_pad>', '<tts_text_bos>',
    '<tts_text_eod>', '<tts_text_bos_single>', '<|audio_pad|>',
)


def reserved_markers(text):
    return [marker for marker in RESERVED_MARKERS if marker in text]


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        raise ValueError('Local judge metadata redirects forbidden')


def _metadata(path,model=None):
    if path not in ('/api/tags','/api/show','/api/ps','/api/version'):
        raise ValueError('Only identity metadata endpoints allowed')
    data=json.dumps({'model':model}).encode() if model else None
    opener=build_opener(ProxyHandler({}),_NoRedirect())
    with opener.open(Request(ENDPOINT+path,data=data,headers={'Content-Type':'application/json'}),timeout=2) as response:
        raw=response.read(2_000_001)
    if len(raw)>2_000_000:
        raise ValueError('Judge metadata too large')
    return json.loads(raw)


def verify_qwen(*,require_resident=False,runtime_version=None):
    version=None
    if runtime_version is not None:
        version=_metadata('/api/version').get('version')
        if not isinstance(runtime_version,str) or version!=runtime_version:
            raise ValueError('Qualified judge runtime version changed')
    tags=_metadata('/api/tags')
    targets=[v for v in tags['models'] if v.get('name',v.get('model')) in (MODEL,MODEL+':latest')]
    if len(targets)!=1 or targets[0].get('digest')!=DIGEST:
        raise ValueError('Pinned judge identity unavailable or changed')
    show=_metadata('/api/show',MODEL)
    params={k:json.loads(v) for k,v in (line.split(None,1) for line in show['parameters'].splitlines())}
    if params!=PARAMETERS or False not in show.get('thinking',{}).get('values',[]):
        raise ValueError('Judge parameters or no-thinking capability changed')
    resident=[v for v in _metadata('/api/ps').get('models',[])
              if v.get('name',v.get('model')) in (MODEL,MODEL+':latest')]
    if len(resident)>1 or (require_resident and not resident):
        raise ValueError('Expected one pinned resident judge after inference')
    if any(v.get('digest')!=DIGEST or type(v.get('context_length')) is not int
           or v['context_length']!=4096 for v in resident):
        raise ValueError('Pinned resident judge identity or usable context changed')
    result={'identity':dict(SNAPSHOT),'parameters':params,'resident_target':resident}
    if runtime_version is not None:result['runtime_version']=version
    return result
