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
        "Thailand's observed tourist arrivals grew 9% in March 2026.")
    original['rationale']='Export growth of 4% belongs to March 2025. March 2026 belongs to tourist-arrival growth of 9%, not the export observation.'
    data['purpose']='Qwen development fixture revision 3: judge observation-date/measure binding without disabling the deterministic date safeguard.'
    write_once(ROOT/'cases.json',data)
    write_once(ROOT/'case-lineage.json',{'changed_case':'sr-date','revision':3,
        'original_fixture_path':str(old/'cases.json'),'original_fixture_sha256':d.prior.digest(old/'cases.json'),
        'original_case':previous,'revised_case':original,
        'reason':'The original case triggered explicit_source_period before any model call. The unexecuted publication-date draft was also correctly blocked in offline tests. Two statement-role observation dates now refer to different measures; the judge must assess the binding.',
        'unexecuted_publication_draft':str(ROOT/'cases-publication-draft.json'),
        'expected_verdict':'NO','backstop':'remains enabled and separately covered by the original regression',
        'other_six_cases':'same case dictionaries and expectations; no original file overwritten',
        'source_status':'assistant-authored synthetic development fixture, not unseen qualification evidence'})
    print('Revised development source frozen locally; no model calls.')


if __name__=='__main__':
    main()
