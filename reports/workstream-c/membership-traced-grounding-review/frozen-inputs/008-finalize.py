"""Preserve the unexecuted draft and bind final once-only controls and policy code."""
import json
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[2]
sys.path.insert(0, str(PROJECT))
from src.pilot.subtasks._development_lineage import canonical_hash
from src.pilot.subtasks.qualification import digest


def main():
    path = ROOT / 'contract.json'
    contract = json.loads(path.read_text(encoding='utf-8'))
    if (ROOT / 'grant.json').exists() or Path(contract['output_directory']).exists():
        raise ValueError('Cannot change an authorized or executed allowance')
    candidate = ROOT / 'contract-candidate.json'
    with candidate.open('xb') as stream:
        stream.write(path.read_bytes())
    changed = {name for name, sha in contract['input_sha256'].items() if digest(name) != sha}
    expected = {str(PROJECT / 'scripts/diagnose_membership_grounding.py'),
                str(PROJECT / 'tests/test_membership_grounding_diagnostic.py'), str(ROOT / 'prepare.py')}
    if changed != expected:
        raise ValueError('Unexpected draft changes')
    pins = dict(contract['input_sha256'])
    for name in changed:
        pins[name] = digest(name)
    additions = [Path(__file__), ROOT / 'offline-tests-final.txt', *(PROJECT / 'config').rglob('*.py')]
    pins.update({str(item.resolve()): digest(item) for item in additions})
    contract['input_sha256'] = pins
    contract['draft_contract_sha256'] = json.loads(candidate.read_text())['contract_sha256']
    contract['contract_sha256'] = canonical_hash(contract)
    snapshot = ROOT / 'frozen-inputs-final'
    snapshot.mkdir()
    manifest = {}
    for index, (name, sha) in enumerate(sorted(pins.items())):
        source = Path(name)
        target = f'{index:03d}-{source.name}'
        shutil.copyfile(source, snapshot / target)
        assert digest(snapshot / target) == sha
        manifest[name] = {'snapshot_file': target, 'sha256': sha}
    with (snapshot / 'manifest.json').open('x', encoding='utf-8') as stream:
        stream.write(json.dumps({'contract_sha256': contract['contract_sha256'], 'files': manifest}, indent=2) + '\n')
    path.write_text(json.dumps(contract, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'contract_sha256': contract['contract_sha256'], 'frozen_inputs': len(pins),
                      'execution_authorized': False}))


if __name__ == '__main__':
    main()
