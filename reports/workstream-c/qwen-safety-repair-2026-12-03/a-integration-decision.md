# A integration ownership decision — prepared scope

Status: concrete offline integration proposal; not applied or activated.
The C prototype and reviewed/follow-up evidence are available. Current repository
ownership assigns runner/shared integration to A; the owner previously chose
“A applies the integration handoff.” This packet does not override that decision.

## Current source behavior

`src/pilot/subtasks/qualification_runner.py:63` defines frozen `LocalSafety`.
Its default path forces the analyst Ollama environment, constructs the generic
GuardrailsRunner, optionally prepends a capacity/power excerpt, then writes a
successful safety result. Exceptions can bypass that artifact write. It has no
Qwen profile, separate judge contract or counter integration. `execute_development`
already starts admission before clients, passes the safety callback to the owned
runner and keeps the parent deadline at 180 seconds including preparation.

`qualification.DevelopmentLedger` hashes the entire contract and verifies all
listed input hashes. Its generic contract supports additional pinned fields;
do not change admission/budget behavior unnecessarily. Historic execution
controllers and exhausted grants remain untouched.

## Proposed files and ownership

- A-owned `src/pilot/subtasks/qualification_runner.py`: add an explicitly selected
  private Qwen path, retaining the existing constructor/default behavior for
  current callers. No implicit profile selection or agent environment overwrite
  in the new path. Keep the generic default path equivalent.
- A-owned `tests/test_subtask_qualification_runner.py`: default compatibility,
  profile/pin rejection, mocked Qwen success/failure diagnostics and cleanup.
- Change `src/pilot/subtasks/qualification.py` only if a demonstrated need remains
  after inspection; its existing identity/once-only/budget behavior must survive.
- C-owned helpers/tests may receive tightly scoped integration corrections.
  Preserve all prior frozen inputs/reviews/results and do not edit D-owned tests.
- No web API, SQLite schema, sequential application, dependencies or library
  versions are in scope. No new worker or delegation is included.

## Concrete implementation passes

1. Validate an optional private judge profile/contract before clients or requests.
   Missing profile retains legacy behavior; unknown profiles or inconsistent/
   incomplete fields fail explicitly. A owns the final internal field names.
2. Freeze separate analyst and judge identities. For Qwen, construct C's private
   counter and fresh one-shot guard inside the owned child. Enforce expected
   asset/metadata hashes, counter version, renderer reference and framed-prompt
   hash at the receiving boundary; reject receipt substitution, not just malformed
   receipts. Keep the actual runtime-parity gate explicit and unqualified.
3. Preserve full evidence and existing excerpt-view semantics, one runner guard
   invocation, zero guard calls for empty claims, C lineage and immutable guarded
   revision. Do not add a model call, repair loop, hidden retry or source clipping.
4. Write one immutable safety artifact for both success and failure in the opt-in
   path. Include partial guard diagnostics before rethrowing original exceptions.
   Retain bounded error classification and exact draft/context hashes. Ensure
   client cleanup without masking the primary error. No approval/export is implied.
5. Targeted fixed-response checks first, then existing owned-runner/recovery/export
   checks. Run one combined offline suite only after this integration changes the
   shared path. Freeze actual source/test evidence and preserve dependencies and
   historical data by hash. Do not infer live/model quality from the offline run.

## Pins available for the frozen integration contract

- Judge: `ami-qwen3.5-judge-4k` at `http://localhost:11434`, digest
  `90984e5da191d8978ca235a3125ca6a0dddb4bbe1d14a008a3939cb60c092be4`.
- Tokenizer asset: `counter-assets.json`, SHA-256
  `20fb2a1d3a643c77afd69a41e936b2d7838a8b33726c67d43695c92e34a5e25d`.
- GGUF metadata section:
  `5d9df24cc135b97ce57d9b8c704fff6c1042f2f4cb6e2786a9233161339f7166`.
- Counter: `qwen35-single-user-no-tools-no-think-v2`.
- Renderer reference: `ollama/v0.40.19/qwen3.5`; this is a reference, not verified
  current runtime identity. Require actual parity qualification before inference.
- Policy SHA-256:
  `a27d5aa66ef5637c7ad6dd3e52404eaeea30f7ef55e0b2d505ee552fd2b8f442`.
- Context/output/temperature: 4096/32/0.001; no thinking or retries. Other model
  parameters remain the pinned values in `_qwen_judge_identity.PARAMETERS`.

## Evidence and acceptance

The latest C suite records 134 targeted offline passes. Historical token totals
match 7/7 retained server traces, without new calls or token-ID/runtime identity
proof. Native runtime parity, A integration, integrated validation and final
review remain open. The v3 Astra grant is closed; later fixes are not represented
as independently reviewed or production-qualified.

Offline acceptance: old constructors/default requests retain their behavior;
missing/foreign profiles or receipts fail before requests; success/failure
artifacts bind the exact draft/evidence; process fencing, review/edit invalidation
and cached export bytes remain intact; manifests/versions/historical evidence do
not drift. Technical failures do not become abstentions or approved reports.

## Decision needed

Either A applies this packet under the existing ownership assignment, or the owner
explicitly transfers this specific offline Qwen integration to this chat. A
transfer would authorize editing the listed files and offline validation only,
with no extra agents. It would not authorize active policy, model/server access,
generation, Ragas, Databricks, approval/export, commit, push or deployment.

After integration and review, prepare a separate bounded actual runtime/workflow
protocol and obtain its grant. Goal completion still requires the agreed actual
quality gates and human adjudication; this packet is preparation only.
