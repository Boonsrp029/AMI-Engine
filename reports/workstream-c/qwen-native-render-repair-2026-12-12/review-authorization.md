# Repaired native-render controller: static follow-up decision

Prepared12 December2026. **No extra delegation or actual execution is authorized.**

- [Frozen manifest](review-manifest.json): **e92c5b5721d9ce9f01c12ada5b3c59f162d8951b44d64e58a03bd75c78c6a55e**, 33 files.
- [Execution contract v7](contract-v7.json): **77aedd0c564b5177679df5552b1ea48e83c69b2377f4ade9a5ac58513711526c**.
- [Received v4 review](astra-review-verbatim.md), [focused patch](repair.diff),
  [current repair report](report.md) and [current validation](validation.json).
-201 current offline passes, zero failures/errors/skips,71 warnings,26.73 seconds.
No current Linux/full-suite/actual quality pass claimed. Socket-blocked inspection
passed. Dependencies, reviewed core and owner evidence unchanged. No native grant
or actual output directory exists. Older unexecuted drafts remain preserved.

## Proposed single follow-up

One read-only GPT-6.2 Astra static safety/integration review of this frozen snapshot
instead of a Git worktree, preferably the same reviewer/context. No edits, tests,
model/server or network access, activation, additional agents, commits or deployment.
Root owns the new controller/helper/tests. The previous one-review allowance is
complete; AGENTS.md requires a fresh delegation grant. The Goal requires Astra
for this security-sensitive supervision review. This decision grants no live run.

Focus on the P1/P2 dispositions, new `_render_supervision.py`, revised controller
and tests. Check original absolute deadline, private nonce/anonymous stdin pipe,
pinned supervisor process liveness and the authenticated one-hop Windows venv
launcher relationship. The marker stores no nonce; the parent supplies it only
through its owned pipe after Popen. Every HTTP/publication gate checks the lease.
EOF/deadline interrupts an orphaned child; parent terminalization/error paths
always close the pipe and attempt owned cleanup, including failed terminal I/O.
Cooperative cancellation preserves the failed/unattempted denominator. Hard kill
can leave partial diagnostics; no unsupported backend-cancellation claim.

Check the strict raw render envelope from pinned Go source. Debug handler leaves
an explicit zero-valued message; converter copies empty role/content. Three
integer zero usage counts are mandatory. Missing/false-valued containers are
rejected by both worker and parent gate. Responses, once-only claim and parent
summary are bound to the original admission. Consider concrete races/failure
paths, not just green tests or hypothetical host compromise.

Verify the manifest and snapshot bytes without executing code. The large tokenizer
asset is hash input: never dump its vocabulary. Inspect XML summary attributes
only. No model/package imports or inference. Provide one concise review with
severity, frozen-file locator and concrete consequence for actionable findings,
then readiness for a separate render allowance, never quality qualification.

Same proposed actual budget remains held: two ordered render POSTs,16 identity
reads, zero intended completions/analyst/NeMo calls;32 output tokens per POST is
retained as error bound if a server ignores the debug extension. Model loading
is possible and requires explicit future scope. Ninety seconds per case including
preparation;190-second wait cutoff+5 cleanup within195 total; no retries/warmups;
stop at first failure. Native-count parity, judge quality, fresh workflow pool,
actual source adjudication and production readiness remain separate.
