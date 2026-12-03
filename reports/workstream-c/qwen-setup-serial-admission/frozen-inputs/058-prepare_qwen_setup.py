"""Single-process setup admission. Default verification makes no server requests.

Execution requires the operator to confirm the exact direct user reply; CLI text
alone is not independent proof of human authorization. No inference is included.
"""
import time
START = time.monotonic()
import argparse
import importlib.util
import json
from pathlib import Path

from scripts.diagnose_membership_grounding import write_once
from src.pilot.subtasks._development_lineage import canonical_hash
from src.pilot.subtasks.qualification import digest

REPLY = 'Authorize corrected local Qwen judge setup only'
LIMITS = {'model_create_commands':1,'command_seconds':60,'cleanup_seconds':5,
          'total_setup_seconds':95,'inference_requests':0,'retries':0}


def inspect(path, expected):
    c = json.loads(Path(path).read_text(encoding='utf-8'))
    if c.get('contract_sha256') != expected or canonical_hash(c) != expected:
        raise ValueError('Setup contract changed')
    if (c.get('phase') != 'qwen_setup_serial_admission' or c.get('limits') != LIMITS
            or c.get('authorization_reply') != REPLY):
        raise ValueError('Setup scope changed')
    if any(digest(p) != sha for p,sha in c['input_sha256'].items()):
        raise ValueError('Pinned input changed')
    return c


def load_engine(path):
    spec = importlib.util.spec_from_file_location('qwen_setup_owned_engine',path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def execute(path, expected, reply, reference, *, loader=load_engine, started=None):
    started = START if started is None else started
    c = inspect(path,expected)
    if reply != REPLY or not isinstance(reference,str) or not reference.strip():
        raise ValueError('New direct setup grant required')
    root = Path(path).resolve().parent
    # Exclusive claim fences interruption, duplicate launches and partial grants.
    write_once(root/'setup-claimed.json',{'contract_sha256':expected,'authorization_reference':reference})
    try:
        # Creation closes this file before anything reads it. There is no
        # independent writer process or timing-dependent prerequisite.
        write_once(root/'setup-grant.json',{'contract_sha256':expected,'human_reply':reply,
            'limits':LIMITS,'authorization_reference':reference,'launcher_sha256':digest(__file__)})
        engine = loader(c['engine_script'])
        engine.ROOT, engine.SHA, engine.START = root, expected, started
        result = engine.main()
        if not (root/'setup-actual/summary.json').exists():
            raise RuntimeError('Setup engine returned without durable terminal evidence')
        return result
    except Exception as error:
        write_once(root/'launch-error.json',{'status':'failed; allowance closed',
            'error_type':type(error).__name__,'automatic_retry':False,
            'model_creation_state':'Inspect retained engine evidence; no retry or deletion authorized'})
        raise


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--contract',required=True,type=Path)
    parser.add_argument('--expected-sha256',required=True)
    parser.add_argument('--execute',action='store_true')
    parser.add_argument('--human-reply')
    parser.add_argument('--authorization-reference')
    args = parser.parse_args(argv)
    inspect(args.contract,args.expected_sha256)
    if not args.execute:
        print(json.dumps({'verified':True,'setup_authorized':False,'server_requests':0}))
        return 0
    return execute(args.contract,args.expected_sha256,args.human_reply,args.authorization_reference)


if __name__=='__main__':
    raise SystemExit(main())
