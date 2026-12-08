# Qwen native-render preflight — preparation only

**No model/server requests, model loading, inference, NeMo calls or activation have run.**
The broader actual-generation quality Goal is incomplete. Previous repair-review
readiness allows this preparation; it does not authorize actual execution.

## Frozen purpose and identity

Obtain independently returned native prompt bytes for two synthetic complete
judge prompts, without accepting equal token counts as proof of equal framing.
Current contract: `contract-v4.json`, SHA-256 **87dcec3a464ccdca62ac7fa23e45203578e8dbb9439f76497020152a6110f01f**.
Earlier unexecuted drafts remain retained and are superseded. All grants remain
absent, and the actual observation directory has not been created.

Local route: `http://localhost:11434/v1/chat/completions`. Existing target:
`ami-qwen3.5-judge-4k`, manifest digest
`90984e5da191d8978ca235a3125ca6a0dddb4bbe1d14a008a3939cb60c092be4`.
Parameters stay 4,096 context /32 output, temperature 0.001, presence penalty 1.5,
top-k 20, top-p 0.95; reasoning stays disabled. Expected runtime is 0.40.19,
matching the source/counter reference. The installed server has not been queried.
Any version/model/parameter mismatch stops the allowance without adaptation.

The two fixtures use fictional facts, not reserved evaluation questions.
`qr-p01` counts 207 prompt tokens plus 32 reserve offline; `qr-p02` counts 230 plus 32,
including Unicode/combining-mark/Thai controls. These are application counts only.
The fixture JSON contains complete prompts, expected frames and receipts; all
input files, assets and installed package versions are pinned in the contract.

## Evidence acquisition and limits

Pinned [API types](https://github.com/ollama/ollama/blob/v0.40.19/api/types.go#L161)
and [OpenAI conversion](https://github.com/ollama/ollama/blob/v0.40.19/openai/openai.go#L749)
carry `_debug_render_only`; the converted response retains `_debug_info`.
The [server render branch](https://github.com/ollama/ollama/blob/v0.40.19/server/routes.go#L3119)
returns the frame before completion. Model scheduling/tokenization can occur
before that return. This is an internal, version-specific capability rather than
an assumed portable public API. Upstream files/hashes are frozen under `references/`;
they do not attest to an installed binary. Runtime support remains unverified.

| Budget | Proposed maximum |
|---|---|
| Ordered cases | Two; second only after first passes every gate |
| Render-only POSTs | Two; same production JSON plus the debug flag |
| Identity reads | Sixteen total: version/tags/show/ps before and after each case |
| Intended completion /analyst /NeMo calls | Zero /zero /zero |
| Inference-capable requests | Two; each retains `max_tokens=32` as an error bound, 64 output tokens across both if a server unexpectedly ignores the extension |
| Per case | 90 seconds including inspection/import/preparation |
| Parent global wait cutoff | 190 seconds, reserving five seconds for owned cleanup |
| Whole protocol | 195 seconds; deadlines/failure exceedances are failures, never successes |
| Retries/warmups | Zero; existing output/grant/claim markers prohibit reuse |

A later execution grant must explicitly cover local model/server access and
possible loading of the existing Qwen model. No downloads, creation, configuration
changes, explicit unloading or concurrent analyst activity are included. The
operator must reserve a serialized local-server window. No grant is issued here.
Unexpected generated content, reasoning, tools, nonzero usage or unsupported
render responses fail the gate and preserve bounded evidence; no fallback request
is made. Post-failure identity verification stays inside the original case budget.
Backend cancellation and OS/storage cleanup timings cannot be independently
established by mocked tests; unknowns are retained, not converted to zero usage.

## Outputs and acceptance

Proposed output: `native-observations-v1/` beside this contract. Per case retain
start/claim markers, request/response hashes and timing trace, the bounded raw
successful HTTP200 render response before JSON parsing, identity checks, exact
native frame hash, immutable result, stdout/stderr. Transport failures may have
only a request/error record, not a response body. Parent summary retains failed
and unattempted cases and refuses qualification/activation claims.

Require exact complete-frame equality, same identities/settings before and after,
one render POST and eight identity requests on a passing case, no emitted answer,
and no retries. Same-looking counts alone are insufficient. The output schema is
`ami-qwen-native-render-observation-v1`; it is deliberately **not** the accepted
`ami-qwen-runtime-parity-v1` report and cannot claim native token-count parity.
Even both passes do not prove judge correctness, answer quality or enterprise
readiness. Current-origin counts/judge controls require the next separately
frozen/authorized diagnostic after this gate.

## Offline evidence

- 36 self-contained controller checks plus 80 existing safety-adapter checks:
**116 passed**; see `offline-frozen.xml` for the final source revision.
- Real fixture preparation used offline Jinja rendering/BPE only. Its first
file-path invocation failed before fixture creation; the corrected module-path
invocation succeeded. Both logs are retained; no model attempt was retried.
- `socket-blocked-inspect-v4.txt`: current contract inspection passed with socket
connect/bind/DNS blocked. Default inspection created no grant or native output.
- The original 40 reviewed snapshot files and ten reviewed production files remain
unchanged. Only a new inactive script/test and separate preparation records added.
- Earlier full 2,231-test runtime result remains historical evidence for unchanged
production code; no new full-suite or Linux/container result is claimed here.
Dependencies and requirements remain unchanged; no package operations performed.

## Required review and remaining Goal gates

The new transport/deadline controller requires the Goal's Astra safety review
under a fresh explicit delegation grant. No additional agent is currently
permitted; no execution grant is requested until review findings are addressed.
No human scoring is needed for byte-equality transport checks.

For eventual workflow qualification: freeze/revalidate the fresh pool and all
source identities before generation, keeping failed r07 and every consumed case
consumed and retaining reservation records. Existing thresholds remain 9/10 complete
supported answers, 2/2 partial answers, 4/4 abstentions, 2/2 conflicts, 2/2 injection
outcomes and zero critical wrong number/date/geography/measure/denominator/scenario
claims. This component protocol does not substitute for those 20 cases or silently
select new ones. Neither those cases nor a workflow run is authorized here.

Inspect every future actual answer against exact source locators and requested
components before advancing. Keep raw composer prose, selected evidence,
application fallback and editorial correction separate. A schema/safety pass is
not source support. Owner source/wording acceptance and stored exact-revision
approval/export remain separate human decisions. No source judgments, benchmark
outputs or approved exports were changed; no reviewer contact/commit/push/deploy.
