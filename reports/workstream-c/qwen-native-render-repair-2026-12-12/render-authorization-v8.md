# Two Qwen native-render preflights — execution decision

Prepared12 December2026. **Ready for authorization request; not authorized.**

## Purpose and frozen identities

Obtain two current-origin native rendered-prompt observations for the integrated
Qwen judge's exact single-user/no-tools/no-thinking request shape. Compare full
native frame bytes with each pinned expected frame. This is not a source-quality
judge test, native token-count measurement or analyst workflow qualification.

- [Reviewed contract v8](contract-v8.json): **ab41ece477fa083908deff8e96cd69a9f164dbd05b5c90e958e868a905d095e8**.
- [37-file review manifest](review-manifest-v8.json):
  **11b8c05077edb817501180c4385e863b66b059d2956ee13059b19ed7d0a4ff1f**.
- [Completed Astra review](astra-v8-review.md): both v7 findings closed; no remaining
  reviewed supervision/response defect blocking this allowance request.
- [Fixtures](fixtures.json): **4553760c8353f2e632f34d8f6734e7820173d1780b3ff0b278e7c690755a2c1e**; exact ordered IDs
  `qr-p01`, `qr-p02`. Synthetic full judge prompts; offline prompt counts207/230,
  reserve32 each. Those are counter expectations, not measured native counts.
- Judge alias `ami-qwen3.5-judge-4k`, exact digest
  `90984e5da191d8978ca235a3125ca6a0dddb4bbe1d14a008a3939cb60c092be4` at `http://localhost:11434`.
  Runtime required: `0.40.19`; installed version unverified.
- Model configuration:4096 context,32 predictions, temperature0.001,
  presence_penalty1.5,top_k20,top_p0.95; reasoning_effort none.
  Seventeen execution inputs and four installed package versions are pinned.
- Fresh output: `native-observations-v1/` in this directory; currently absent.
  Grant file `render-grant.json` is absent. A file-shaped grant cannot replace
  explicit chat authorization or satisfy current runtime support by itself.

## Exact scope and limits

| Item | Maximum / rule |
|---|---|
| Ordered attempts | qr-p01 once; qr-p02 only if every first-case gate passes |
| Render route | Two localhost `/v1/chat/completions` POSTs with `_debug_render_only:true` |
| Read-only identity metadata |16 requests across before/after checks; `/api/version`, `/api/tags`, `/api/show`, `/api/ps` only |
| Analyst / NeMo / Ragas |Zero |
| Intended completions |Zero; rendering may schedule/load the existing model |
| Unexpected generation bound |32 output tokens per POST,64 combined if the server ignores the extension; reject any generated response |
| Time |90seconds per complete case, including preparation/terminalization;190second global wait cutoff plus5 cleanup within195 total |
| Retries / warmups |Zero |
| Model modifications |No creation, download, reconfiguration or explicit unload |
| Stop |First failure, changed identity/source, unexpected completion, missing render extension, budget failure or standing90%-usage threshold |

Inspect server/model metadata only inside this separately authorized allowance.
If installed runtime differs, retain failed/unattempted status and stop before
rendering; do not install, change the pin or silently switch routes. Metadata
requests remain bounded even after a render failure. Never retry a started case.

## Acceptance and retained results

Worker requires the original-deadline supervised pipe/nonce lease and exclusive
claim. Parent independently checks exact raw rendered bytes, complete typed empty
message/usage envelope, request trace, original source and admission identity.
Full elapsed time after terminalization gates advancement. Store raw response,
request hashes/trace, identity before/after, counter receipt, exit/timing, failures
and exact unattempted denominator. EOF/deadline/owned cleanup does not establish
server-side cancellation; report that and unavailable internal usage/cost honestly.

If both pass, report sampled native framing only. Keep `native_token_counts_verified`
false. Do not fabricate `ami-qwen-runtime-parity-v1` evidence, invoke the integrated
judge, run the candidate20pool, or approve/export a revision. The separate
[count-stage proposal](../qwen-qualification-chain-2026-12-12/qualification-chain.md)
explains remaining measured-count and subsequent development/quality gates.

No owner numerical scoring is needed for synthetic transport failures. Later new
assessable briefs require human source/wording review and exact-revision approval.
This allowance excludes other workflows, hosted inference, Databricks, publication,
deployment, reviewer contact, alerts, dependency changes and extra agents.

## Execution preparation after a grant

Only after an explicit matching chat grant, record its exact text/reference and
call the reviewed supervisor once with contract-v8.json and its exact hash. The
controller rechecks every input and refuses existing output/claims. If this decision
is delayed, recheck hashes, package versions and shared usage offline first; do
not perform server metadata probes outside the grant. No command has run here.

AGENTS.md says “Do not start LLM generation, Ragas, hosted inference or live
Databricks work without explicit authorization covering its purpose, budget and
scope.” The Goal also requires a purpose/scope/budget grant. The just-completed
static review explicitly authorized no model/server access; this request is separate.
