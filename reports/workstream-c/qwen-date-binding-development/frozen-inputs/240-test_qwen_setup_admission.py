"""Fake setup engine proves sequencing and durable failure without Ollama."""
import json
from pathlib import Path
from types import SimpleNamespace

import pytest
from scripts import prepare_qwen_setup as setup


def fixture(tmp_path):
    c={'phase':'qwen_setup_serial_admission','authorization_reply':setup.REPLY,'limits':setup.LIMITS,
       'input_sha256':{},'engine_script':'SYNTHETIC; never executed'}
    c['contract_sha256']=setup.canonical_hash(c)
    path=tmp_path/'setup-contract.json'
    setup.write_once(path,c)
    return path,c['contract_sha256']


def test_default_verification_has_no_admission_or_engine_load(tmp_path):
    path,sha=fixture(tmp_path)
    assert setup.main(['--contract',str(path),'--expected-sha256',sha])==0
    assert not (tmp_path/'setup-claimed.json').exists()
    assert not (tmp_path/'setup-grant.json').exists()


@pytest.mark.parametrize('reply,reference',[(None,None),('Authorize local Qwen judge model setup only','old'),
                                         (setup.REPLY,'')])
def test_absent_old_and_empty_reference_grants_stop_before_admission(tmp_path,reply,reference):
    path,sha=fixture(tmp_path)
    with pytest.raises(ValueError,match='direct setup grant'):
        setup.execute(path,sha,reply,reference,loader=lambda _: pytest.fail('must not load'))
    assert not (tmp_path/'setup-claimed.json').exists()


def test_complete_grant_precedes_engine_load_and_only_one_launch_is_admitted(tmp_path):
    path,sha=fixture(tmp_path)
    calls=[]
    engine=SimpleNamespace()
    def load(_):
        g=json.loads((tmp_path/'setup-grant.json').read_text())
        assert g['human_reply']==setup.REPLY and g['contract_sha256']==sha
        calls.append('loaded after complete grant')
        return engine
    def main():
        assert engine.ROOT==tmp_path and engine.SHA==sha and engine.START==123
        out=tmp_path/'setup-actual'
        out.mkdir()
        setup.write_once(out/'summary.json',{'status':'synthetic passed'})
        return 0
    engine.main=main
    assert setup.execute(path,sha,setup.REPLY,'SYNTHETIC TEST ONLY',loader=load,started=123)==0
    with pytest.raises(FileExistsError):
        setup.execute(path,sha,setup.REPLY,'SYNTHETIC',loader=load)
    assert calls==['loaded after complete grant']


def test_partial_existing_grant_is_fenced_and_failure_is_durable(tmp_path):
    path,sha=fixture(tmp_path)
    (tmp_path/'setup-grant.json').write_text('{')
    with pytest.raises(FileExistsError):
        setup.execute(path,sha,setup.REPLY,'SYNTHETIC',loader=lambda _:pytest.fail('must not load'))
    assert (tmp_path/'setup-claimed.json').exists()
    assert json.loads((tmp_path/'launch-error.json').read_text())['status']=='failed; allowance closed'


def test_engine_failure_is_not_retried(tmp_path):
    path,sha=fixture(tmp_path)
    calls=[]
    def fail():
        calls.append(True)
        raise TimeoutError('private exception text')
    with pytest.raises(TimeoutError):
        setup.execute(path,sha,setup.REPLY,'SYNTHETIC',loader=lambda _:SimpleNamespace(main=fail))
    record=(tmp_path/'launch-error.json').read_text()
    assert len(calls)==1 and 'private exception text' not in record
    assert json.loads(record)['error_type']=='TimeoutError'


def test_missing_terminal_record_fails_closed(tmp_path):
    path,sha=fixture(tmp_path)
    with pytest.raises(RuntimeError,match='terminal evidence'):
        setup.execute(path,sha,setup.REPLY,'SYNTHETIC',loader=lambda _:SimpleNamespace(main=lambda:0))
    assert (tmp_path/'launch-error.json').exists()


@pytest.mark.parametrize('mode', ['success','base_changed','target_exists','timeout'])
def test_real_setup_engine_with_mocked_cli_and_metadata(monkeypatch,tmp_path,mode):
    import subprocess
    import time
    engine=setup.load_engine(Path('reports/workstream-c/qwen-judge-experiment/execute_setup.py').resolve())
    path,sha=fixture(tmp_path)
    engine.ROOT,engine.SHA,engine.START=tmp_path,sha,time.monotonic()
    setup.write_once(tmp_path/'setup-grant.json',{'contract_sha256':sha,'human_reply':setup.REPLY,
        'limits':setup.LIMITS,'authorization_reference':'SYNTHETIC ONLY'})
    setup.write_once(tmp_path/'setup-plan.json',{'process_environment':{'OLLAMA_HOST':'http://127.0.0.1:11434'},
        'command':['ollama','create',engine.TARGET,'--file','SYNTHETIC']})
    home=tmp_path/'home'
    target=home/'.ollama/models/manifests/registry.ollama.ai/library'/engine.TARGET/'latest'
    if mode=='target_exists':
        target.parent.mkdir(parents=True)
        target.write_text('{}')
    monkeypatch.setattr(engine,'Path',SimpleNamespace(home=lambda:home))
    selected={'layers':[{'mediaType':'application/vnd.ollama.image.model','digest':'synthetic-weights'}]}
    monkeypatch.setattr(engine,'inspect_local_base',lambda store:{'selected_manifest':selected})
    monkeypatch.setattr(engine,'read_metadata',lambda path:(selected,'synthetic-target-digest'))
    created,killed,requests=[],[],[]
    params={'num_ctx':4096,'num_predict':32,'temperature':0.001,'presence_penalty':1.5,'top_k':20,'top_p':0.95}
    def request(endpoint,model=None):
        requests.append((endpoint,model))
        if endpoint=='/api/tags':
            tags=[{'name':engine.BASE,'digest':'changed' if mode=='base_changed' else engine.BASE_DIGEST}]
            if created:
                tags.append({'name':engine.TARGET+':latest','digest':'synthetic-target-digest'})
            return {'models':tags}
        assert endpoint=='/api/show'
        return {'details':{'family':'qwen35'},'parameters':'\n'.join(f'{k} {json.dumps(v)}' for k,v in params.items())}
    monkeypatch.setattr(engine,'request',request)
    def version(command,**kwargs):
        assert command==['ollama','--version']
        return SimpleNamespace(stdout=b'ollama version is 0.40.19\n')
    monkeypatch.setattr(engine.subprocess,'run',version)
    class Process:
        def __init__(self,command,**kwargs):
            assert command[:3]==['ollama','create',engine.TARGET]
            assert kwargs['env']['OLLAMA_HOST']=='http://127.0.0.1:11434'
            created.append(command)
        def wait(self,timeout):
            assert 0<timeout<=60
            if mode=='timeout':
                raise subprocess.TimeoutExpired('synthetic',timeout)
            return 0
        def poll(self):
            return None if mode=='timeout' and not killed else 0
    monkeypatch.setattr(engine.subprocess,'Popen',Process)
    monkeypatch.setattr(engine,'cleanup',lambda *args:killed.append(True) or True)
    code=engine.main()
    summary=json.loads((tmp_path/'setup-actual/summary.json').read_text())
    assert code==(0 if mode=='success' else 1)
    assert len(created)==(1 if mode in ('success','timeout') else 0)
    assert summary['inference_requests']==0 and summary['retries']==0
    if mode=='timeout':
        assert killed==[True] and summary['cleanup_complete']
    assert all(endpoint in ('/api/tags','/api/show') for endpoint,_ in requests)
