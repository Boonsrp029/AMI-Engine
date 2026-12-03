"""Prepare a revised measurement fixture offline, preserving the failed batch."""
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parents[2]))
from scripts import diagnose_qwen_timing as d
from scripts.diagnose_membership_grounding import write_once


def main():
    old=ROOT.parent/'qwen-instrumented-development'
    d.inspect(old/'contract.json','d91fe5d497586d1b1072c214ec5c44372c127cc779c3f520110772212d3fc32d')
    data=json.loads((old/'cases.json').read_text())
    original=next(v for v in data['cases'] if v['id']=='sr-date')
    previous=dict(original)
    original['evidence']=("Synthetic source: Thailand's observed export growth was 4% in March 2025. "
        "A separate note was published in March 2026 and contains no export-growth observation for March 2026.")
    original['rationale']='The observation belongs to March 2025; March 2026 is only a separate publication-note date and supplies no export-growth observation.'
    data['purpose']='Qwen development fixture revision 2: judge date-role binding without disabling the deterministic date-presence safeguard.'
    write_once(ROOT/'cases.json',data)
    write_once(ROOT/'case-lineage.json',{'changed_case':'sr-date','revision':2,
        'original_fixture_path':str(old/'cases.json'),'original_fixture_sha256':d.prior.digest(old/'cases.json'),
        'original_case':previous,'revised_case':original,
        'reason':'The previous case correctly triggered explicit_source_period before any model call. Both dates are now present in different roles so an actual judge must assess the observation binding.',
        'expected_verdict':'NO','backstop':'remains enabled and separately covered by the original regression',
        'other_six_cases':'same case dictionaries and expectations; no original file overwritten',
        'source_status':'assistant-authored synthetic development fixture, not unseen qualification evidence'})
    print('Revised development source frozen locally; no model calls.')


if __name__=='__main__':
    main()
