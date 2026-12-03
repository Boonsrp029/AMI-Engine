"""Read-only local metadata for an explicitly granted Qwen diagnostic worker."""
import json
from urllib.request import Request, build_opener, ProxyHandler, HTTPRedirectHandler

from scripts._qwen_judge import TARGET

DIGEST = '90984e5da191d8978ca235a3125ca6a0dddb4bbe1d14a008a3939cb60c092be4'
PARAMETERS = {'num_ctx':4096,'num_predict':32,'temperature':0.001,
              'presence_penalty':1.5,'top_k':20,'top_p':0.95}
SNAPSHOT = {'provider':'ollama','model':TARGET,'digest':DIGEST,'endpoint':'http://localhost:11434'}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        raise ValueError('Local metadata redirects forbidden')


def metadata(path, model=None):
    if path not in ('/api/tags','/api/show','/api/ps'):
        raise ValueError('Only read-only metadata endpoints allowed')
    data=json.dumps({'model':model}).encode() if model else None
    opener=build_opener(ProxyHandler({}),NoRedirect())
    with opener.open(Request(SNAPSHOT['endpoint']+path,data=data,
        headers={'Content-Type':'application/json'}),timeout=2) as response:
        raw=response.read(2_000_001)
    if len(raw)>2_000_000:
        raise ValueError('Metadata too large')
    return json.loads(raw)


def verify(snapshot):
    if snapshot != SNAPSHOT:
        raise ValueError('Unexpected Qwen diagnostic identity')
    tags=metadata('/api/tags')
    matches=[v for v in tags['models'] if v.get('name',v.get('model')) in (TARGET,TARGET+':latest')]
    if len(matches)!=1 or matches[0].get('digest')!=DIGEST:
        raise ValueError('Derived model identity changed')
    show=metadata('/api/show',TARGET)
    params={k:json.loads(v) for k,v in (line.split(None,1) for line in show['parameters'].splitlines())}
    if params!=PARAMETERS or False not in show.get('thinking',{}).get('values',[]):
        raise ValueError('Model parameters or thinking capability changed')
    resident=metadata('/api/ps').get('models',[])
    relevant=[v for v in resident if v.get('name',v.get('model')) in (TARGET,TARGET+':latest')]
    if any(v.get('context_length',0)>4096 for v in relevant):
        raise ValueError('Runtime context exceeds the declared 4K bound')
    return {'model':matches[0], 'parameters':params,'thinking':show['thinking'],
            'resident_target':relevant,'placement_note':'Runtime metadata only; missing placement stays unavailable.'}
