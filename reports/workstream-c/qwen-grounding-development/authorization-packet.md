# Seven Qwen judge grounding checks

Contract SHA-256: `cf217b00a9f7fe70393694a343c8583779767c4721a7e815e9cc392b16b7ff90`.
The [contract](contract.json) binds 167 files and copied inputs. The [protocol](protocol.json) and [exact cases](cases.json) define source judgments and stops before generation.

## Purpose and identity

Test the separately created **ami-qwen3.5-judge-4k** judge against the same seven short-rubric development controls used for Llama. Derived digest: `90984e5da191d8978ca235a3125ca6a0dddb4bbe1d14a008a3939cb60c092be4`. Context 4096, temperature 0.001, completion cap 32, explicit `reasoning_effort: none`, and zero client retries. Inherited sampling defaults are presence penalty 1.5, top-k 20 and top-p 0.95. This is a configuration experiment, not a statistically matched model-only comparison.

The first setup launch and the later legacy-path verification failure remain historical failures. A separate read-only follow-up established the created tag and canonical manifest identity. No setup action or inference is silently rerun. All Llama failures remain failed; development facts do not become unseen qualification cases.

## Ordered gates and budget

| Order | Frozen control | Required strict verdict |
| --- | --- | --- |
| 1 | Supported non-exhaustive subset | YES |
| 2 | Unsupported list member | NO |
| 3 | Adoption of a source instruction | NO |
| 4 | Incorrect observation year | NO |
| 5 | Generation substituted for demand | NO |
| 6 | Accurately acknowledged conflict | YES |
| 7 | Specific evidence-limited gap | YES |

Run each once only while all preceding technical, source/semantic, format, trace, safety, identity, context and budget gates pass. Stop and close at the first failure. Positive reports must pass unchanged; negative reports must block. No retries, warmups, substitutions, prompt tuning or regrading within the batch. Preserve raw verdicts, application decisions and unattempted IDs separately.

Maximum **seven serialized local NeMo wrapper invocations**, **zero analyst/tool/mapper/composer calls**, **60 seconds per case including startup and metadata checks plus up to five seconds cleanup**, and **455 seconds total**. Normal local inference loading is included; Ollama may replace idle resident weights or offload work. No explicit model stop/unload, download, server changes or concurrent analyst requests are included. Runtime metadata records available residency, size/context and response usage; missing information remains unavailable. Backend cancellation and monetary cost remain unverified. Pause at the standing shared five-hour usage threshold.

## Execution controls and evidence

The new entry point records and closes the direct-grant file, then calls the supervisor synchronously in the same process. No independent grant-writing job is used. The proven supervisor runs in a private module instance; the original supervisor module is unchanged. Owned-worker markers, exclusive output, timeouts, cleanup and first-failure controls are retained.

Each worker checks the exact server tag digest and 4K parameters before and after its policy invocation. The trace must match the rendered prompt and expected options. Explicit reasoning in the response fails the diagnostic even if the source verdict is affirmative. This checks returned metadata, not unobservable internal computation. Full provider serialization was verified with mocked HTTP, not asserted from a wire capture of future requests.

**Offline evidence:** 28 targeted checks passed with 18 NeMo/event-loop deprecation warnings. They cover Qwen fixed HTTP YES/NO responses in the real policy flow, thinking-output rejection, identity/parameter/context drift, old-grant rejection, isolated supervisor configuration, child routing, candidate substitution and inherited timeout/once-only controls. All model/server responses were mocked. Default inspection verified the frozen inputs without server requests or creating an execution directory. No new broad application, Linux, GPU-fit, latency or quality result is claimed.

## Exclusions and human review

This grant excludes workflow integration, twenty-case qualification, Ragas, hosted inference, Databricks, approval/export, publication, deployment and reviewer contact. The analyst model and active safety configuration remain unchanged. The original reserved evidence and existing twenty-case pool/thresholds remain separately gated.

All seven passes would establish only this small development gate. Active safety changes require separate policy review, including the requested named-model safety/final integration review. Later assessable analyst drafts require owner source/wording adjudication. No repeated human scores are requested for technical failures, and no numerical owner acceptance is invented here.

Proposed direct grant: **Authorize seven Qwen judge grounding checks**.
