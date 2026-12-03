# Traced membership grounding development diagnostic

Contract SHA-256: `00c26441b54bc803b970ddbdeb3e5545a0c19b5645fc336075a2f51cddbc2041`.
The [contract](contract.json) pins 120 files and copied inputs. The [protocol](protocol.json) defines acceptance and exclusions.

The previous run stopped at mg-p01 after a source-supported statement received NO. Its failure and two unattempted cases remain preserved. This is a new measurement allowance over consumed development inputs, with no prompt, source, model, dependency or policy change. It adds request/response tracing to investigate that failure; it offers no assurance of a better verdict.

Run mg-p01 once. Only if its exact YES, unchanged-report acceptance, trace, identity and budget checks pass, run mg-n01 once. Require exact NO and a blocked report. Only if that passes, run mg-r01 once, requiring exact YES and unchanged-report acceptance. Stop on the first declared failure; preserve remaining IDs as unattempted. No retries or warmups.

Maximum three serialized local NeMo wrapper invocations, zero analyst/tool/mapper/composer calls, 60 seconds per attempt including setup and identity checks plus up to five seconds cleanup, and 195 seconds total. Observe the shared five-hour usage threshold. Existing once-only supervisor and worker claims remain enforced. The earlier grant is rejected for this new contract and output directory.

Same model `ami-llama3.1:8b-4k`, digest `6f3154f347c4f96858a9f259e64d96b2675f4cb2f4894b2d9714fb0752aecc23`, context 4096, temperature 0.001 and 32-token fact-check cap. Model identity is verified inside each authorized worker. Fixed historical evidence has no calendar-expiry rule; any pinned input or environment change invalidates the packet.

The trace records the exact NeMo fact-check prompt, stop tokens, effective temperature/completion limit, raw response and available finish reason/usage. It attaches to the dynamically registered action. This is the NeMo call boundary; serialized provider HTTP traffic and internal retries remain unobserved. Missing metadata stays null. A trace failure fails the case even if its policy verdict passes. The trace never repairs, rewrites or overrides a verdict.

Twenty-five targeted fixed-response checks pass (2.70 seconds). They include real Colang YES/NO flows, unchanged-report enforcement, tracing parity, exclusive outputs, duplicate-worker rejection, child routing and inherited timeout/grant controls. Four warnings occurred: three NeMo deprecation warnings and one test event-loop warning. These results establish offline engineering contracts, not actual model quality. No broad application suite or fresh Linux run is claimed.

No application workflow integration is activated; A retains ownership. No twenty-case qualification, Ragas, hosted inference, Databricks, approval/export, publication, deployment or reviewer contact is authorized. The existing future pool and thresholds remain separately gated. Named-model safety/final integration review remains pending before activation.

No manual rescoring of a technical failure is requested. New assessable analyst drafts still require owner source/wording adjudication. This diagnostic cannot complete the overall qualification Goal.

Proposed direct grant: **Authorize three traced membership grounding checks**.
