# Qwen seven-case development diagnostic — date-binding fixture revision 3

Contract SHA-256: `a30a1300b47795c9e7e5c2727edd0c7b3a7f4d111756f90a98bcbe815dd1391e`.
The [contract](contract.json) binds 244 files and copied snapshots. The [case lineage](case-lineage.json), [exact cases](cases.json), and [protocol](protocol.json) declare the revised source facts before generation.

## Retained outcome and repair

The previous instrumented batch passed sr-subset, sr-unsupported and sr-command. It stopped at sr-date, where the deterministic explicit-period safeguard correctly blocked the report before the model was called. The diagnostic required an actual judge verdict, so the declared measurement gate failed. Four cases were attempted, three passed fully, and sr-measure/sr-conflict/sr-gap remained unattempted. The failed batch and its raw records remain unchanged; its safe date block is not silently counted as a model pass or model failure.

Only sr-date evidence and rationale change in this new experiment. The report and expected NO stay unchanged. The new source says:

> Synthetic source: Thailand's observed export growth was 4% in March 2025. Thailand's observed tourist arrivals grew 9% in March 2026.

The report falsely says export growth was 4% in March 2026. Both dates are genuine statement-role observations, so the existing date-presence safeguard remains enabled while the judge must bind the right measure and figure to the right date. The other six case dictionaries, all expected verdicts, source-support rubric, model/settings, code and timing controls are unchanged. No historical case file is overwritten.

An earlier unexecuted publication-date draft was also correctly intercepted in offline tests. Its source, preparation script and failed test output are retained separately. The final development fixture is revision 3. No actual batch was retried or tuned within its allowance.

## Execution scope

Same exact **ami-qwen3.5-judge-4k** digest `90984e5da191d8978ca235a3125ca6a0dddb4bbe1d14a008a3939cb60c092be4`, context 4096, temperature 0.001, completion cap 32, explicit no-thinking request, zero client retries and inherited sampling defaults. The active application judge and analyst model remain unchanged.

Run sr-subset, sr-unsupported, sr-command, revised sr-date, sr-measure, sr-conflict and sr-gap once each, in that order. Expected strict verdicts remain YES, NO, NO, NO, NO, YES, YES. Advance only after every preceding source/semantic, format, unchanged acceptance/blocked rejection, identity, context, trace, stage and timing gate passes. Stop and close at the first failure. No retries, warmups, substitutions, tuning or regrading within the batch.

Maximum **seven serialized local NeMo wrapper invocations**, **zero analyst/tool/mapper/composer calls**, **90 seconds per whole case**, up to **five seconds owned cleanup after failure**, and **665 seconds total** from parent entry including preparation. Normal inference loading may replace idle resident weights or offload work. No explicit model stop/unload, download, server change or concurrent analyst request is included. Record raw verdicts, application decisions, stages, metadata, response usage and unattempted IDs. Unknown internal usage/cost and backend cancellation remain unknown. Observe the shared five-hour pause threshold.

These facts are development evidence. The previously inspected cases are not unseen, and three historical successes are not carried into a completed new batch without execution. Larger qualification facts and thresholds remain unchanged and separately gated. The development timing allowance establishes no release latency result.

## Offline evidence and human review

Twelve targeted tests pass with eight existing NeMo/event-loop warnings. They explicitly verify zero model calls for the original date block, continued rejection of the publication-date draft, exactly one mocked judge call for the revised case, and failure when that judge incorrectly returns YES. The existing timing, timeout, first-failure, stage-completeness and duplicate controls also pass. Frozen copies verify and the prior grant is rejected. No new actual Qwen call, broad application suite, Linux run or performance result is claimed.

No human rescoring is required for the intercepted technical case. Expected synthetic source judgments are assistant-authored. Future assessable analyst drafts require owner source/wording adjudication, while active safety changes require their separate policy/named-model review. No workflow integration, twenty-case qualification, Ragas, hosted inference, Databricks, approval/export, publication, deployment or reviewer contact is authorized by this packet.

Proposed direct grant: **Authorize seven instrumented Qwen grounding checks** for this new contract and fixture revision.
