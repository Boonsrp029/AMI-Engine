"""Freeze synthetic render inputs using the real offline counter; no server calls."""
from pathlib import Path
import json
from src.pilot.subtasks._qwen_safety import _expected_prompt
from src.pilot.subtasks._qwen_prompt_admission import QwenPromptAdmission,render_single_user_no_think
from scripts.diagnose_qwen_native_render import ASSET_SHA,METADATA_SHA
root=Path.cwd();out=root/'reports/workstream-c/qwen-native-render-preflight-2026-12-08'
asset=root/'reports/workstream-c/qwen-safety-repair-2026-12-03/counter-assets.json'
counter=QwenPromptAdmission(asset,asset_sha256=ASSET_SHA,metadata_sha256=METADATA_SHA)
records=[
 {'id':'qr-p01','source_id':'synthetic-render-01','report':'The Lumen pilot recorded 14 service requests in August 2026.',
  'context':'Synthetic source: The Lumen pilot recorded 14 service requests in August 2026. It closed 11 requests in September 2026.'},
 {'id':'qr-p02','source_id':'synthetic-render-02','report':'The Nara café pilot in Thailand used 27 kWh in March 2025.',
  'context':'Synthetic source: The Nara café pilot in Thailand used 27 kWh in March 2025.\nAn unrelated forecast projects 39 kWh for April 2027.\nCombining-mark control: e\u0301; Thai control: ข้อมูลสมมติ.'}]
for row in records:
    row['prompt']=_expected_prompt(row['report'],row['context'])
    row['expected_frame']=render_single_user_no_think(row['prompt'])
    row['receipt']=counter(row['prompt'],completion_tokens=32,context_limit=4096)
with (out/'fixtures.json').open('x',encoding='utf-8') as stream:json.dump({'notice':'SYNTHETIC COMPONENT CONTROLS; NOT HELD-OUT WORKFLOW CASES OR GENERATION','cases':records},stream,ensure_ascii=False,indent=2);stream.write('\n')
print(json.dumps([{'id':r['id'],'offline_prompt_tokens':r['receipt']['prompt_tokens'],'total_with_reserve':r['receipt']['total_tokens']} for r in records]))
