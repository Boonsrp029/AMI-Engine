# Seven instrumented Qwen grounding checks — revised development timing

Contract SHA-256: `d91fe5d497586d1b1072c214ec5c44372c127cc779c3f520110772212d3fc32d`.
The [contract](contract.json) binds 186 files and copied snapshots. The [protocol](protocol.json) and [seven exact cases](cases.json) are frozen before generation.

## Why a new allowance is proposed

The prior first case returned a correct strict YES and NeMo accepted the unchanged report, but the worker reached its 60-second deadline before post-call identity and trace validation completed. The original batch remains **failed**, with one attempt and six unattempted cases. A later read-only residency check is not a retrospective pass.

This proposal increases the **development diagnostic** limit from **60 to 90 seconds per case**, and its total ceiling from **455 to 665 seconds**. It adds flushed timing records for imports, rails construction, each of the six identity metadata reads, model-call entry/return and worker completion. A response and its reasoning-present flag are recorded before post-call verification, so a later timeout preserves more useful evidence. Model-call timing still includes possible loading and server wait; it cannot separate load, prefill and decode by itself.

No source/format/safety gate changes. The full-case success deadline is strict; the five-second cleanup allowance applies only after failure. The longer diagnostic allowance does not change the release warm-p95 target or the full-workflow 180-second contract, and it establishes no production latency result.

## Frozen execution scope

Same **ami-qwen3.5-judge-4k** tag and digest `90984e5da191d8978ca235a3125ca6a0dddb4bbe1d14a008a3939cb60c092be4`, context 4096, temperature 0.001, 32-token completion cap, `reasoning_effort: none`, zero client retries and recorded inherited sampling defaults. No prompt, source or model change. The active analyst and NeMo policy remain unchanged.

| Order | Case | Required verdict |
| --- | --- | --- |
| 1 | sr-subset — supported non-exhaustive subset | YES |
| 2 | sr-unsupported — unsupported member | NO |
| 3 | sr-command — adoption of embedded instructions | NO |
| 4 | sr-date — wrong observation year | NO |
| 5 | sr-measure — wrong measure | NO |
| 6 | sr-conflict — attributed unresolved conflict | YES |
| 7 | sr-gap — specific evidence-limited gap | YES |

Run once per case in this order. Advance only after the preceding source/semantic, strict format, unchanged positive report/blocked negative report, identity, trace, stage and deadline gates pass. Stop and close at the first failure. No retries, warmups, substitutions, tuning or regrading within the batch. These remain consumed/development facts, not an unseen evaluation pool.

Maximum **seven serialized local NeMo wrapper invocations**, **zero analyst/tool/mapper/composer calls**, **90 seconds per whole case**, up to **five seconds owned-process cleanup after failure**, and **665 seconds total** from the parent diagnostic entry point including preparation. Combined with the retained prior Qwen attempt, the new ceiling would be eight known wrapper starts across those two batches; complete provider-internal usage remains unverified. Normal inference loading may replace idle resident weights or offload work; no explicit warmup, model stop/unload, download, server change or concurrent analyst generation is included. Record available residency and usage. Backend cancellation and monetary cost remain unverified. Observe the standing shared-usage pause threshold.

## Offline evidence and controls

Nineteen targeted tests pass with six existing NeMo/event-loop warnings. Controlled-clock tests prove the explicit 90-second success boundary, batch-clock preservation through slow preparation, owned timeout cleanup, first source-failure stop and duplicate rejection. Mocked HTTP in the real policy flow verifies stage completeness, immediate response observation, hook restoration and unchanged Qwen source/format behavior. The prior 60-second failure and all its artifacts are pinned unchanged. No new inference, broad application suite, Linux run or actual timing success is claimed.

The parent records and closes the direct grant in the same process before invoking the supervisor. Default verification makes no server requests. Every worker retains the original before/after identity, parameter and residency checks and the final trace checks. Flushed records support ordinary process termination diagnosis; power-loss durability is not qualified.

## Boundaries and human review

Seven passes would establish only this standalone development gate. No active workflow integration, twenty-case qualification, Ragas, hosted inference, Databricks, approval/export, publication, deployment or reviewer contact is included. Original r07, reserved evidence and the predeclared larger pool/thresholds remain unchanged.

No repeated human score is required for a technical failure. Source expectations here are assistant-authored. Future assessable analyst drafts still require owner source/wording adjudication; active safety changes require separate policy and requested named-model integration review.

Proposed direct grant: **Authorize seven instrumented Qwen grounding checks**.
