# Native-render preflight: offline implementation plan

## Current behavior and gap

The repaired qualification callback requires independently sourced native framing
and native-token-count evidence. Existing offline BPE agreement and seven retained
historical usage totals do not provide current native rendered bytes. Runtime
execution remains held. The completed repair review allows protocol preparation.

Pinned upstream v0.40.19 source exposes `_debug_render_only` through the same
OpenAI chat route. It returns `_debug_info.rendered_template` before completion.
It can still schedule/load/tokenize a model before returning; this is not a
metadata-only operation. No installed-server support is assumed or tested here.
See `reference-manifest.json`; these are upstream files, not runtime attestation.

## Ownership and small passes

Root owns new `scripts/diagnose_qwen_native_render.py`, its focused tests and this
separate evidence directory. Shared A/C runtime, dependencies and APIs stay intact.
No other agents are authorized. No integration owner or architecture change needed.

1. Freeze two synthetic complete judge prompts, counter receipts and source pins.
2. Implement inspect-by-default standalone admission, strict loopback rendering,
   immutable per-case observations and parent-owned deadlines/stop rules.
3. Verify with fixed responses, mocked subprocess/HTTP and socket-blocked inspect.
   Freeze a reviewable execution proposal only after targeted checks pass.

## Proposed component scope and acceptance

Two render observations, once each, second conditional on first passing. Per case:
identity before (version/tags/show/ps), one render-only POST on the existing local
OpenAI route, identity after. Require v0.40.19, unchanged model/parameters, exact
native bytes equal the application frame, no generated content/reasoning/tools or
positive usage. Request JSON differs from the production payload only by the
explicit render-only extension. Native observations retain their actual origin.

Ceiling: two render-only requests plus sixteen identity reads; zero completion,
analyst or NeMo calls. Up to ninety seconds per case including preparation, five
seconds cleanup on failure, 195 seconds total. Zero retries or warmups; stop at
first failure/usage threshold. Loading the existing Qwen model must be included
in any later explicit grant. No creation/download/unload commands are proposed.

Output schema must be a render-observation schema, NOT a qualification-accepted
runtime-parity report. Even both passes establish no native token-count parity,
judge correctness, workflow quality, owner acceptance or production readiness.
Native-count/judge development follows separately with its own frozen budget.
Fresh workflow evaluation pools and existing category thresholds remain separate;
no reserved facts are opened or substituted for this component preparation.

## Human and security boundaries

No human source scoring for synthetic transport checks. A concrete execution
packet needs the required safety review and an applicable server/render grant;
this plan grants neither. Current counter/settings/publication controls stay as
reviewed. If the installed version or render extension is unsupported, stop and
retain the failure; do not fall back to generation, raw mode or another endpoint.
