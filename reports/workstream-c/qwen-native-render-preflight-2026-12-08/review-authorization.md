# Native-render controller: one static safety-review decision

Prepared8 December2026. **This packet grants no review delegation or execution.**

## Concrete frozen input

[Manifest](review-manifest.json): **49530e22c6ed42aa0da4805303313149b6a994e397c5c5a846ec12da341f3729**, 28 files in `review-inputs/`.
Current executable contract is [v4](contract-v4.json), SHA-256
**87dcec3a464ccdca62ac7fa23e45203578e8dbb9439f76497020152a6110f01f**. Unexecuted drafts v1–v3 are preserved but superseded.
[Preparation report](report.md) records purpose, sources, budgets, limitations and
human-review boundaries. [Offline XML](offline-frozen.xml):116 passed, zero
failures/errors/skips,71 warnings,14.07seconds (36 controller plus80 adapter checks).
[Socket-blocked inspection](socket-blocked-inspect-v4.txt) passed; no grant or
actual observations exist. Current reviewed production code is unchanged.

## Proposed single delegation

One concise read-only GPT-6.2 Astra safety review of this frozen snapshot instead
of a Git worktree. No edits, tests, model/server access, AMI inference, activation,
extra agents, commits, publication or deployment. Root retains implementation
ownership. AGENTS.md requires an explicit fresh delegation grant; prior static
review allowances are consumed. The Goal requires Astra for security-sensitive
review of the new transport/execution controller. No actual-run grant is requested.

Check the new `diagnose_qwen_native_render.py` controller and self-contained tests;
inspect the pinned upstream extension/middleware/response/dispatch fields and the
existing identity/counter helper. The large tokenizer asset is hash input: verify
its hash and inspect only selected header fields, never dump the vocabulary.
Inspect XML summary attributes rather than dumping full cases.

Assess admission and once-only worker/parent fences, exact parsed fixture/hash
binding, canonical receipt checks, strict localhost routing/proxy/redirect/auth
behavior, 8 identity reads plus1 render per case,90-second case budget and190-second
wait cutoff plus5-second cleanup inside195 total. Check stop-on-first-failure,
parent result validation, failure/post-identity diagnostics and unknown cleanup.
The payload must equal reviewed production JSON plus only `_debug_render_only`.
Actual installed support, native-token parity and model quality are unverified.

The intended future run has two ordered render-only requests and16 identity reads,
zero intended completion/analyst/NeMo calls. Rendering can load/tokenize the
existing model. The32-token wire cap remains on each inference-capable POST:
unexpected generated output is failure, with at most64 requested output tokens
across both posts if a server ignores the extension. No fallback/retry/warmup.
Outputs intentionally cannot satisfy the accepted runtime-parity schema; this
component cannot qualify answers or approve/export a draft.

Return one concise static review with severity, frozen-file line locator and
consequence for actionable defects; distinguish readiness to request the render
allowance from qualification. Unknown installed-runtime facts remain unverified,
not invented coding defects. No further agent delegation is included.
