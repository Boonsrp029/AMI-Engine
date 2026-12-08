# Owner-authorized offline Qwen integration — 3 December 2026

Implemented under “Authorize this chat’s offline Qwen integration.” No additional
agent, actual model/server request, runtime measurement, policy activation,
dependency change, commit, push or deployment was included. The previous ownership
blocker is resolved for this narrow integration. Overall quality qualification
remains incomplete.

## Resulting behavior

- Existing `LocalSafety` positional arguments and defaults remain supported. Its
  original generic guard and environment handling stay on the default path.
- The optional private profile validates complete frozen judge pins and captures
  an immutable canonical contract. Its callback/profile, analyst snapshot and
  asset/runtime-report identities must match the admitted ledger before clients.
- The owned child builds the private Qwen counter and a fresh guard. Receipt
  provenance is checked against the expected asset, metadata, counter version,
  renderer and raw/framed prompt identities. Existing C strict prompt, HTTP,
  response, context, reserved-token and source-validation checks remain in force.
- A bounded, matching native-runtime evidence report is required before guard
  creation. No real such report was created. The selected runtime version is
  checked before/after alongside the model identity. Tests use explicitly
  synthetic reports and mocked services, not fabricated operational evidence.
- Full context and existing capacity/power evidence views are preserved. The
  Qwen path does not rewrite analyst environment variables. The original model
  snapshot remains separate from the judge snapshot.
- Regular failures retain partial guard diagnostics in an immutable safety
  artifact before propagating the primary error. Cleanup/IO errors do not grant
  approval or hide a primary failure. Parent fencing, claim/unit/subtask lineage,
  exact-revision review/export and zero guards for empty claims remain intact.

The existing generic `DevelopmentLedger` implementation did not need changes.
No Store, scheduler, web API, public Draft, prompt, dependency or model-setting
change is included. The new private module is `_qwen_qualification.py`; the
controlled integration point is `qualification_runner.py`.

## Actual offline validation

| Check | Terminal result | Evidence |
|---|---|---|
| Initial integration/default checks | 32 passed, 16.89 s | `pass1.xml` |
| Targeted integration, counter, guard and owned-runner checks | 176 passed, 67 warnings, 47.08 s | `targeted.xml` |
| Full maintained Windows offline suite | 2,206 passed, 117 warnings, 645.96 s | `full-offline.xml` |
| Dependency consistency | Exit 0, “No broken requirements found.” | Observed command: `.venv-pilot-clean/Scripts/python.exe -m pip check` |

All tests use the existing `.venv-pilot-clean` environment. Warning types arise
from existing FastAPI, MLflow and NeMo integrations; no warning-driven package
upgrade was attempted. The full run was required because the shared qualification
runner changed; no duplicate full run was made. No new Linux/container build or
remote-CI result is claimed.

New tests cover profile/pin rejection, contract mutation/pickling, receipt
substitution, missing/unverified/corrupt runtime evidence, runtime-version drift,
failure artifacts, cleanup/IO error precedence, unchanged environment, full
context/excerpt preservation and ledger binding. A real owned process exercises
the opt-in callback with child-local fixed services, including empty claims.
Its Store remains `needs_review`, never automatically approved.

## Remaining gates

1. Final integrated safety review must cover this revision. The prior v3 Astra
   review and v4 follow-up are retained historical inputs, not its approval.
2. Actual current-runtime tokenizer/renderer evidence and packaged asset paths
   remain unqualified. The parity loader verifies consistency and origin hashes;
   a report's declarations cannot prove its measurements occurred. The operator
   must qualify actual origin/provenance under a separate concrete protocol.
3. A fresh source/model/prompt-bound development protocol and applicable call/time
   grant are required before inference. Earlier allowances remain closed. Only
   passing development gates can precede a separately granted frozen qualification.
4. Actual model quality and required human source/wording adjudication remain
   incomplete. Owner acceptance, independent usefulness and production operation
   remain separate gates.

No manual source scoring is needed for these engineering tests. No real analyst
outputs were generated or approved/exported. Historical source snapshots, owner
judgments, failures and reserved facts remain protected; see the integrity record
and source manifest saved beside this report.
