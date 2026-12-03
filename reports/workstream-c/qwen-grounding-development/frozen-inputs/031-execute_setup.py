"""Once-only owner-authorized local model setup. No inference endpoints exist here."""
import time
START = time.monotonic()
import json
import os
from pathlib import Path
import subprocess
import sys
from urllib.request import Request, build_opener, ProxyHandler, HTTPRedirectHandler

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[2]))
from scripts._qwen_judge import BASE, BASE_DIGEST, TARGET, inspect_local_base, read_metadata
from scripts.diagnose_membership_grounding import write_once, cleanup, terminate_owned
from src.pilot.subtasks._development_lineage import canonical_hash
from src.pilot.subtasks.qualification import digest

SHA = 'e436c8f993dadabb9ccf3d65f97deaeb976b94e8709a842961daa1764db68cbc'


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise ValueError('Metadata redirects forbidden')


def remaining(cap):
    seconds = min(cap, 95-(time.monotonic()-START))
    if seconds <= 0:
        raise TimeoutError('Setup total deadline reached')
    return seconds


def request(path, model=None):
    if path not in ('/api/tags','/api/show'):
        raise ValueError('Only read-only metadata endpoints permitted')
    data = json.dumps({'model':model}).encode() if model else None
    opener = build_opener(ProxyHandler({}),NoRedirect())
    with opener.open(Request('http://127.0.0.1:11434'+path, data=data,
                             headers={'Content-Type':'application/json'}), timeout=remaining(3)) as response:
        raw = response.read(2_000_001)
    if len(raw)>2_000_000:
        raise ValueError('Oversized metadata')
    return json.loads(raw)


def matching(tags, name):
    return [m for m in tags['models'] if m.get('name',m.get('model')) in (name,name+':latest')]


def main():
    c = json.loads((ROOT/'setup-contract.json').read_text())
    assert c['contract_sha256']==SHA and canonical_hash(c)==SHA
    assert all(digest(p)==sha for p,sha in c['input_sha256'].items())
    grant = json.loads((ROOT/'setup-grant.json').read_text())
    assert grant['contract_sha256']==SHA and grant['human_reply']==c['authorization_reply']
    assert grant['limits']==c['limits'] and grant['authorization_reference']
    out = ROOT/'setup-actual'
    out.mkdir(exist_ok=False)
    write_once(out/'admission.json',{'contract_sha256':SHA,'grant_sha256':digest(ROOT/'setup-grant.json'),
                                   'implementation_sha256':digest(__file__)})
    summary = {'status':'failed; allowance closed','create_commands':0,'inference_requests':0,
               'retries':0,'model_loaded_for_generation':False,'target':TARGET}
    process = None
    try:
        plan = json.loads((ROOT/'setup-plan.json').read_text())
        env = dict(os.environ, **plan['process_environment'])
        cli = subprocess.run(['ollama','--version'], env=env, capture_output=True, timeout=remaining(5), check=True)
        assert cli.stdout.decode().strip()=='ollama version is 0.40.19'
        store = Path.home()/'.ollama/models'
        base = inspect_local_base(store)
        target_path = store/'manifests/registry.ollama.ai/library'/TARGET/'latest'
        assert not target_path.exists(), 'Target exists; never overwrite'
        tags = request('/api/tags')
        sources = matching(tags,BASE)
        assert len(sources)==1 and sources[0]['digest']==BASE_DIGEST
        assert not matching(tags,TARGET), 'Server target exists; never overwrite'
        show_base = request('/api/show',BASE)
        assert show_base.get('details',{}).get('family')=='qwen35'
        write_once(out/'before.json',{'base':base,'base_server_digest':sources[0]['digest'],
                                    'target_absent':True,'base_parameters':show_base.get('parameters')})
        assert all(digest(p)==sha for p,sha in c['input_sha256'].items())
        write_once(out/'create-started.json',{'command':plan['command'],'attempt':1})
        with (out/'stdout.txt').open('xb') as stdout, (out/'stderr.txt').open('xb') as stderr:
            process = subprocess.Popen(plan['command'], env=env, stdout=stdout, stderr=stderr,
                start_new_session=os.name!='nt', creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
            summary['create_commands']=1
            code = process.wait(timeout=remaining(60))
        summary['returncode']=code
        assert code==0, 'Creation command failed'
        tags_after = request('/api/tags')
        target = matching(tags_after,TARGET)
        assert len(target)==1
        assert matching(tags_after,BASE)[0]['digest']==BASE_DIGEST
        show = request('/api/show',TARGET)
        envelope, envelope_sha = read_metadata(target_path)
        selected = envelope
        if envelope_sha != target[0]['digest']:
            assert any(v.get('digest')=='sha256:'+target[0]['digest'] for v in envelope['layers'])
            selected, actual_sha = read_metadata(store/'blobs'/('sha256-'+target[0]['digest']))
            assert actual_sha==target[0]['digest']
        kinds = {'application/vnd.ollama.image.model','application/vnd.ollama.image.projector',
                 'application/vnd.ollama.image.template'}
        original_layers = {v['mediaType']:v['digest'] for v in base['selected_manifest']['layers'] if v['mediaType'] in kinds}
        actual_layers = {v['mediaType']:v['digest'] for v in selected['layers'] if v['mediaType'] in kinds}
        assert actual_layers==original_layers
        params = {}
        for line in show['parameters'].splitlines():
            key, value = line.split(None,1)
            params[key]=json.loads(value)
        expected = {'num_ctx':4096,'num_predict':32,'temperature':0.001,
                    'presence_penalty':1.5,'top_k':20,'top_p':0.95}
        assert params==expected, 'Unexpected derived parameters'
        assert all(digest(p)==sha for p,sha in c['input_sha256'].items())
        inspect_local_base(store)
        write_once(out/'after.json',{'target_metadata':target[0],'server_show':show,
            'local_manifest':selected,'local_envelope_sha256':envelope_sha,'parameters':params,
            'model_projector_template_layers_match_base':True})
        summary.update(status='passed; setup allowance closed', derived_digest=target[0]['digest'],
                       parameters=params, pinned_inputs_unchanged=True)
    except Exception as error:
        summary['error_type']=type(error).__name__
        if process is not None and process.poll() is None:
            summary['cleanup_complete']=cleanup(process,terminate_owned,time.monotonic)
        summary['target_creation_state']='Inspect retained metadata; no retry or deletion authorized'
    summary['elapsed_seconds']=time.monotonic()-START
    if summary['elapsed_seconds']>95:
        summary['status']='failed total deadline; allowance closed'
    write_once(out/'summary.json',summary)
    print(json.dumps(summary))
    return 0 if summary['status'].startswith('passed') else 1


if __name__=='__main__':
    raise SystemExit(main())
