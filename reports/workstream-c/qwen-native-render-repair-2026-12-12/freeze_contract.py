from pathlib import Path
import hashlib,json
from importlib.metadata import version
root=Path.cwd();out=root/'reports/workstream-c/qwen-native-render-repair-2026-12-12';old=root/'reports/workstream-c/qwen-native-render-preflight-2026-12-08'
c=json.loads((old/'contract-v4.json').read_text());previous=c.pop('contract_sha256')
assert all(version(p)==v for p,v in c['package_versions'].items()),'Installed package drift requires separate handling'
with (out/'fixtures.json').open('xb') as stream:stream.write((old/'fixtures.json').read_bytes())
paths=[Path(p) for p in c['input_sha256'] if Path(p).name!='fixtures.json']
paths += [out/'fixtures.json',root/'scripts/_render_supervision.py',root/'tests/test_render_supervision.py']
paths=list(dict.fromkeys(paths))
c.update(output_directory=str(out/'native-observations-v1'),fixtures=str(out/'fixtures.json'),
    input_sha256={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
    supersedes_unexecuted_contract_sha256=previous,
    supersession_reason='Repair reviewedP1 live-supervisor/original-deadline admission andP2 strict render envelope; old snapshot retained, zero actual attempts.',
    controller_admission='private-stdin-capability-original-monotonic-deadline-v1')
c['contract_sha256']=hashlib.sha256(json.dumps(c,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
with (out/'contract-v5.json').open('x',encoding='utf-8') as stream:json.dump(c,stream,indent=2);stream.write('\n')
print(json.dumps({'contract_sha256':c['contract_sha256'],'input_files':len(paths),'package_versions_unchanged':True,'live_grant_present':(out/'render-grant.json').exists()}))
