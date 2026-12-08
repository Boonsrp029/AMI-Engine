# Optional Qwen qualification safety profile

This private integration was implemented under the owner's explicit offline grant
on 3 December 2026. It does not select Qwen for the application, authorize a run,
activate policy, update dependencies or change the default sequential workflow.

## Selection and default compatibility

`LocalSafety` retains its existing positional arguments and defaults. New optional
`judge_profile` and `judge_contract` fields select the Qwen qualification path.
Both absent retains the old generic guard and environment handling. Unsupported
profiles, partial fields or mismatched pins fail before clients or requests.

The supported private profile is `concurrent-qwen-grounding-dev-v1`. Its counter
version is `qwen35-single-user-no-tools-no-think-v2`; these are separate identities.
The callback captures a canonical contract at construction and rejects later
mutation, including mutation after pickling into an owned worker.

The optional contract contains exactly:

| Field | Required value or evidence |
|---|---|
| `judge_identity` | Exact `_qwen_judge_identity.SNAPSHOT`, separate from the analyst identity |
| `model_parameters` | Exact `_qwen_judge_identity.PARAMETERS`, including 4096 context and 32-token completion cap |
| `policy_sha256` | Exact pinned C source-support policy hash |
| `asset_path`, `asset_sha256` | Readable tokenizer asset and its frozen SHA-256 |
| `metadata_sha256` | Originating GGUF metadata identity |
| `counter_version` | Exact current private counter version |
| `renderer_reference` | Exact counter rendering reference |
| `runtime_parity_path`, `runtime_parity_sha256` | Qualified native-runtime report and its frozen SHA-256 |

Before the owned runner creates a Store or calls a client, the callback/profile
must match the ledger contract's `judge_profile`/`judge_contract`, its analyst
snapshot must match the frozen generation snapshot, and the asset/report must
appear in `input_sha256`. Existing admission, four-main-call/one-safety-wrapper
limits, 180-second parent deadline, once-only markers and source-review gates
remain unchanged. A grant-shaped file or parity report is not user authorization.

## Runtime-parity report boundary

The runtime report is a bounded, hash-pinned JSON evidence input. It requires:

- Schema `ami-qwen-runtime-parity-v1` and the matching judge identity, asset hash,
  metadata hash, counter version and renderer reference.
- `native_rendering_verified` and `native_token_counts_verified` explicitly true.
- A concrete `runtime_version` and nonempty observations. Each observation binds
  the raw prompt hash, expected/native framed-prompt hashes, and positive equal
  native/counter input-token counts within the context allowance.

The parser checks consistency, hashes and shape; it cannot prove that the reported
measurements occurred. The operator must inspect real origin/provenance and freeze
that report under an applicable qualification protocol. Test reports are marked
synthetic and generated only under temporary test directories. They are not real
runtime qualification records. This implementation creates no actual parity
report and provides no boolean or environment switch that manufactures one.

The selected guard verifies the pinned runtime version through the local
`/api/version` metadata endpoint before/after the check, alongside the existing
model digest, parameters and resident context checks. The generic identity helper
retains its original three metadata reads when no runtime version is requested.
All metadata/preparation/cleanup time consumes the same parent deadline. Abrupt
worker termination cannot guarantee a post-check or backend cancellation.

The retained seven historical input-token matches strengthen evidence for their
recorded setup, but do not supply current-runtime framing/count qualification.
Do not relabel those traces or offline BPE comparisons as the missing report.

## Guard, receipts and artifacts

The counter and one-shot guard are built inside the owned child. The receiving
callback checks the frozen asset/metadata pins, counter version, renderer
reference, raw prompt hash and independently computed framed-prompt hash before
the provider boundary. Existing strict count/score/parser checks remain active.
The native HTTP hook also binds the exact supported wire request. No repair,
extra judge, clipping, streaming or retry is introduced.

The new profile preserves the full source context and existing capacity/power
excerpt views. It never changes analyst routing/environment variables. Empty
claims retain zero owned-runner safety invocations and cannot gain approval/export.

For admitted checks, one immutable `<case>.safety.json` records draft/report/context
hashes, contract identity, returned verdict and available partial diagnostics.
Regular guard/parity/counter/identity failures create a failed artifact before
propagating the original error. Cleanup failures cannot turn rejection into
acceptance or mask an earlier failure. Unwritable artifacts are not silently
treated as durable; the attempt fails. Pre-admission invalid contracts and an
already-existing immutable artifact fail without starting a new guard.

The parent runner still owns fencing, claim/unit/subtask lineage, final revision
publication and review/export state. A positive safety artifact is not proof of
successful parent publication or human approval. Exact revision controls remain
in the Store and existing runner.

Available judge response usage is retained in diagnostics. Safety-wrapper counts,
observed provider starts, reported tokens and complete internal accounting remain
different measures. The existing result-level unavailable-accounting label is
preserved; do not infer cost or unseen internal usage from it.

## Qualification still required

Offline tests use fixed responses, synthetic reports and mocked services. They
establish wiring, rejection, cleanup and persistence contracts, not model quality.
Current native-runtime qualification, integrated safety review, packaged asset
paths/connectivity and separate policy/run authorization remain required. Local
loopback qualification does not establish container or Databricks connectivity.

No human numerical scoring is requested for technical failures. New actual outputs
need source/wording adjudication, and approved export still requires human approval
of that exact stored revision. Preserve all consumed cases, historic judgments,
failed attempts and source snapshots. No inference allowance is open here.


## 8 December offline review repairs

The completed integrated Astra review identified case/artifact misbinding,
partial judge-pair admission and contradictory token-count acceptance. The
repairs bind every typed `LocalSafety` callback to the admitted case, exact plan
query and resolved ledger directory before Store or identity-client access.
The runner rejects a partial judge profile/contract independently of callback
type. Both missing/null fields still select the existing generic path.

For this non-streaming local profile, a positive integer native `input_tokens`
count is compared with the admitted complete prompt count. Confirmed disagreement
or malformed parsed counts fail closed, with the parsed count and comparison retained.
Cached prompt tokens remain part of the complete input count, not a subtraction.
The installed parser uses `None` for absent usage and zero for a missing prompt
count inside a usage object; these are labeled `unavailable`, never `matched`.
An explicit null, negative, boolean or noninteger input count inside a usage
object is malformed and rejected before framework statistics consume it, when
the SDK has returned a response. A native null count without a total can fail
earlier during SDK parsing (`None + completion_tokens`). That path fails closed
with an error and no parsed response/count comparison; raw malformed wire usage
is not captured. Response-retention guarantees apply only after successful SDK
parsing, not to every upstream transport/parser failure.
Unavailable usage alone does not manufacture a mismatch or prove runtime parity.

See [the repair evidence](../../reports/workstream-c/qwen-review-repairs-2026-12-08/report.md).
The initial launcher failure came from sandbox access denial, not an absent
Python installation. The confirmed existing Python 3.12.10 environment is used
with the required tool permission. Current targeted/full results are recorded in
the repair evidence; the prior 2,206-test result predates these repairs. No
dependencies were changed and no actual model calls or activation were performed.
Further integrated review and runtime qualification remain separate gates.
