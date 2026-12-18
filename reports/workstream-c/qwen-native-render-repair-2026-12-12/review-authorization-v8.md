# Native-render v8 safety follow-up decision

Prepared12 December2026. **No new reviewer or live execution is authorized.**

[Manifest](review-manifest-v8.json): **11b8c05077edb817501180c4385e863b66b059d2956ee13059b19ed7d0a4ff1f**, 37 files.
[Execution contract](contract-v8.json): **ab41ece477fa083908deff8e96cd69a9f164dbd05b5c90e958e868a905d095e8**.
[Current report](report-v8.md), [small delta](v7-to-v8.diff),
[received v7 review](astra-followup-v7.md), [204 offline passes](v8-integrated.xml).

## Proposed grant

One concise read-only GPT-6.2 Astra static safety follow-up, preferably the same
reviewer/context, using this frozen packet instead of a Git worktree. No edits,
tests, model/server/network access, activation or additional agents. Root owns the
inactive diagnostic/helper/tests; A-owned application runtime stays unchanged.
The last one-review grant is completed. AGENTS.md says “Use parallel agents only
when the user explicitly requests delegation or parallel agent work.” The Goal
requires Astra for security-sensitive/final integration review, so fresh permission
is required for review of this changed source. This grants no live render run.

Verify the manifest and snapshot hashes without execution. Start with the v7
findings and v7-to-v8 delta. Check full elapsed time after terminalization before
advancement; canonical result publication only after live lease AND exclusive
claim; failed/claim-losing workers release leases without contaminating output.
Inspect supervision/response gates for concrete residual issues. Older report,
reference sources and red results are historical context; current results are204.
Do not dump the large tokenizer vocabulary; hash it. Inspect XML summary only.
Report severity, frozen file/line locator and concrete consequence for actionable
findings; conclude readiness for a separate render allowance, never qualification.

Current-runtime support and actual quality remain unverified. Proposed live budget
is unchanged and held: two ordered render POSTs, sixteen identity requests, zero
intended completions/NeMo/analyst calls; bounded32 tokens per POST if unsupported;
possible model loading;90seconds/case,195total, no retries/warmups, stop on failure.
No owner scoring is required for these synthetic technical failures. Later actual
briefs still need human source/wording review and exact-revision approval/export.
