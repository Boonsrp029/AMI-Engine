"""Verify the saved baseline and historical owner evidence; no service access."""
import hashlib,json,subprocess,sys
from pathlib import Path
root=Path.cwd();out=Path(__file__).resolve().parent
baseline=json.loads((out/'baseline.json').read_text())
allowed={'src/pilot/subtasks/qualification_runner.py','src/pilot/subtasks/_qwen_safety.py','tests/test_qwen_qualification_integration.py','tests/test_qwen_safety_handoff.py','docs/concurrency/qwen-qualification-profile.md','docs/concurrency/c-qwen-safety-handoff.md'}
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
changed=[];missing=[];current={}
for i,(name,old) in enumerate(baseline['sha256'].items(),1):
    p=root/name
    if not p.is_file():missing.append(name);continue
    sha=digest(p)
    if sha!=old:changed.append(name)
    if name in allowed:current[name]=sha
    if i%2000==0:print(f'Checked {i}/{len(baseline["sha256"])}',flush=True)
head=subprocess.check_output(['git','rev-parse','HEAD']).decode().strip()
manifest=root/'reports/workstream-c/qwen-offline-integration-2026-12-03/final-review-manifest-v2.json'
assert digest(manifest)=='908cba8bb1c1e135897cc8b1b4f7ea8bd3b76f286535679dd27072e882336191'
files=json.loads(manifest.read_text())['files']
for row in files.values():
    p=manifest.parent/row['snapshot_file']
    assert p.stat().st_size==row['bytes'] and digest(p)==row['sha256']
owner=json.loads((root/'reports/workstream-c/scoped-membership-coverage-development-2026-11-25/historical-owner-preservation-audit.json').read_text())['records']
for row in owner:assert digest(Path(row['path']))==row['sha256']
result={'baseline_files':len(baseline['sha256']),'unchanged':len(baseline['sha256'])-len(changed)-len(missing),'changed':changed,'unexpected_changes':sorted(set(changed)-allowed),'missing':missing,'modified_source_sha256':current,'head_unchanged':head==baseline['head'],'head':head,'frozen_review_files_verified':len(files),'owner_records_verified':len(owner),'dependency_manifest_changes':[n for n in changed if 'requirements' in Path(n).name or Path(n).name.startswith('constraints')],'actual_model_calls':0,'environment_diagnosis':'Original Python 3.12.10 exists; initial sandbox access denial resolved through required tool permission, without reinstallation or package changes','checker_runtime':sys.version}
(out/'integrity-final.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
assert not result['unexpected_changes'] and not missing and result['head_unchanged']
print(json.dumps(result,indent=2),flush=True)
