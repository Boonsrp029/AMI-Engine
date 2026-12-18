# Native-render admission and response repairs

Root owns scripts/diagnose_qwen_native_render.py and tests/test_qwen_native_render.py.
No shared runtime/API/dependency changes or additional agents authorized.

Pass1: Current persistent start-marker admission does not prove live supervision.
Bind each once-only claim to a parent-held private anonymous stdin pipe, unpredictable
nonce hash, direct parent PID and original absolute monotonic deadline. Do not
write start admission until preparation budget checked. Terminalize each case on
exit; fence requests/results against closed admission/dead parent/deadline. Pipe
EOF watchdog terminates an orphaned owned child; backend cancellation still unknown.
Validate with stale markers, no handshake, expired original deadlines, creation
failure, parent EOF and real synthetic pipe subprocesses. No model endpoints used.

Pass2: Replace missing/false-valued message/usage defaults with explicit structure
and type validation. Require the pinned debug envelope: explicit empty role/content, no tools/reasoning and
well-typed present usage before checking zero counts. Preserve missing-usage
semantics explicitly; malformed data must not release second case. Synthetic
raw-response regressions cover validator and independent parent gate.

Run affected fixed tests then controller+adapter checks. Preserve prior failed
snapshots, source/owner/exports and constraints. Freeze new source/contract only
after checks. Required further static safety review needs a fresh grant; execution
and actual quality remain held and require separate applicable budgets.

Response pass implemented first because it is independent; admission pass follows.
