# C-to-A Qwen safety handoff — inactive prototype

Status: scoped offline integration applied by this chat under the owner's explicit
3 December grant. The default workflow has not selected this profile. No workflow
generation, policy activation, publication or deployment is authorized here.
The general A ownership assignment remains; the owner transferred this specific
offline Qwen integration only. Scheduler, Store and public APIs were not changed.

## Integrated offline checkpoint

`LocalSafety` now has optional private `judge_profile`/`judge_contract` fields.
Absent fields retain the original path. The opt-in path binds the callback to the
frozen ledger, checks asset/runtime-evidence pins before clients, validates receipt
provenance, preserves full context and writes failure diagnostics before raising.
A separate runtime-version check applies only to the opt-in profile. No actual
runtime-parity report is supplied by this implementation.

The combined targeted run passes **176 tests**, including a real spawned runner
with child-local mocked services. The full maintained Windows offline suite
passes **2,206 tests**, with 117 dependency/deprecation warnings. `pip check`
reports no broken requirements. These are offline engineering results only.

See [profile behavior and evidence requirements](qwen-qualification-profile.md)
and `reports/workstream-c/qwen-offline-integration-2026-12-03/` for the exact
source/validation record. Final integrated safety review, current-runtime parity,
packaging/connectivity and separate active-policy/generation authorization remain
open. The earlier v3 reviewer did not review this integrated revision.

## Latest: v3 Astra review and offline follow-up

The owner-authorized v3 review verified all 21 frozen files and confirmed the
original four findings repaired at prototype level. It found three new issues:
reserved control markers in data, insufficient final HTTP-payload binding, and
missing post-call identity evidence on failures. The review is retained at
`reports/workstream-c/qwen-safety-repair-2026-12-03/astra-review-v3.md`.

All three were reproduced by seven failing offline regressions before repair.
The follow-up now passes **134 targeted tests**, 67 existing NeMo warnings:
report/evidence control markers fail before model/metadata calls and preserve
original inputs in diagnostics; the serialized request must exactly match the
admitted messages/model/options; failure-path post-checks retain the primary
error and record secondary identity failures separately. No automatic input
rewriting, provider retry, safety bypass or activation is introduced.

Counter version is now `qwen35-single-user-no-tools-no-think-v2`. All 33 reserved
CONTROL/USER_DEFINED token strings from the pinned asset are rejected in input
data. The prior 35-case BPE comparison is historical. Current replay retains 34
matching ordinary inputs and one expected reserved-input rejection, rather than
silently presenting the earlier control-marker case as currently admissible.

The v3 review did not review these later fixes. A's integrated revision still
needs final review, actual native tokenizer/renderer parity, frozen expected
asset/provenance pins, and separate active-policy/generation authorization.
Details: `reports/workstream-c/qwen-safety-repair-2026-12-03/v4-follow-up.md`.

## 3 December 2026 review repair checkpoint

The authorized read-only GPT-6.2 Astra review of frozen snapshot v2 completed on
29 November. It found four activation blockers. Each was reproduced by a failing
offline regression before repair. The original review and snapshot remain intact.
The C-owned repair now passes 59 targeted offline checks (50 existing NeMo
warnings), including the unchanged sequential grounding tests. Results and
source-bound evidence are in `reports/workstream-c/qwen-safety-repair-2026-12-03/`.
No actual model/server calls, active configuration changes or A-owned edits were
made. The repaired revision has not received a new independent Astra review.

| Review finding | Implemented repair | Evidence and remaining boundary |
|---|---|---|
| Full intended prompt not bound | Independently render the pinned policy with the complete report/context; compare the exact NeMo prompt before token admission/provider invocation | Altered evidence, report and policy fail before provider; multiline/Unicode and section-label/Jinja-like source text survive native request serialization. This proves byte binding, not semantic entailment. |
| Resident identity/context too weak | Every matching resident requires the pinned digest and integer context length exactly 4096; duplicate residents fail | Empty residency permitted before a cold call; post-call residency required if a request started. Metadata is checked before/after, not atomically with external model-server activity. |
| Positive rail not tied to observed YES | Require exactly one valid captured completion and the unchanged strict affirmative parser in addition to NeMo acceptance | Negative, explanatory, empty or absent observations cannot be overridden by a positive rail. No response repair. |
| Native inference route unresolved | Instance-owned native HTTP client disables environment proxies and redirects; fixed local POST route, no credentials, no retries, direct HTTP 200 required | Actual construction path exercised with a mocked transport under hostile proxy/key environment. Redirect/error responses fail once. Client cleanup verified. No live-network claim. |

The private `identity_check` callback now receives `require_resident=False`
before checking and `require_resident=True` after a request starts. A should use
the default identity verifier in runtime, not test callbacks. Native-client
cleanup is available through the instance framework's `aclose()`; A must retain
owned-process lifetime/deadline cleanup and not reuse a one-shot guard.

That checkpoint assigned counter preparation to A. The subsequent ownership
recheck below corrects that assignment; A still owns integration and activation.
This checkpoint authorizes neither activation nor inference.

## 3 December 2026 private counter follow-on

The authoritative ownership table in `workstream-a.md` gives C the trusted safety
callback and A the runner/shared boundaries. C has therefore supplied an inactive
`_qwen_prompt_admission.py` callback prototype and
`scripts/prepare_qwen_counter_assets.py`, without changing A-owned files. Earlier
reports assigning all counter implementation to A remain historical checkpoints.

The extractor verifies the small manifest/config/template blobs and reads GGUF
metadata only. Its frozen 7,968,573-byte asset contains the actual vocabulary,
merges, token types and embedded template. Weight bytes were not rehashed. The
prototype preserves Qwen35 token IDs, control/user-defined tokens, excludes UNUSED
entries, uses the Qwen35 split pattern, and counts the complete single-user,
no-tools, no-thinking framing plus 32 output tokens. It rejects over-4096 totals
and foreign assets/settings. The existing callback shape is preserved; receipts
add internal framed-prompt, asset and counter-version provenance.

Targeted combined validation passes **85 tests**, 51 existing NeMo warnings.
Thirty-five different-fact synthetic cases also produce identical token IDs in
tokenizers and tiktoken implementations. That comparison uses the same model
assets/split specification; it is not parity with the installed Ollama runtime.
The tagged renderer reference is v0.40.19, but the actual server version/rendering
and native tokenizer parity have not been verified by these offline checks.

Details, asset identities and retained tests are in
`reports/workstream-c/qwen-safety-repair-2026-12-03/counter-prototype-report.md`.
The adapter and counter remain inactive, without any automatic integration or
generation. The subsequent v3 review and its offline repairs are recorded above;
final integrated review remains pending.

## Current source and evidence

`qualification_runner.LocalSafety` currently constructs `GuardrailsRunner` and
temporarily selects its model through the analyst environment. Its separate
capacity/power evidence views remain the only accepted view modes. The generic
guard also reads the analyst provider/model environment. All those source files
are unchanged by this handoff.

The separately granted Qwen date-binding development contract
`a30a1300b47795c9e7e5c2727edd0c7b3a7f4d111756f90a98bcbe815dd1391e`
passed seven fixed-report controls through actual NeMo/Qwen inference. It used
seven wrappers/captured calls, no analyst generation, no retries/warmups, 131.891
seconds and reported 1,375 input/14 output tokens. This is a small development
gate, not fresh financial-workflow qualification or general judge accuracy.
Original Llama, timing and intercepted-date failures remain unchanged. The date
fixture revision is explicitly recorded; no failed case was silently regraded.

Evidence: `reports/workstream-c/qwen-date-binding-development/findings.json`.
The adapter below is a new runtime path with offline evidence only; that earlier
standalone success does not qualify its integration.

## C-owned prototype

- `src/pilot/subtasks/_qwen_safety.py`: `QwenGroundingGuard`, `build_config` and
  per-instance non-streaming response monitor. No global patches or environment
  writes. One validation/model-call ceiling per guard instance.
- `src/pilot/subtasks/_qwen_judge_identity.py`: fixed local model identity,
  parameters and runtime-context checks. No generation endpoints, proxies or
  redirects. Import has no server side effects.
- `src/pilot/subtasks/_qwen_source_support.txt`: byte-identical copy of the tested
  short rubric, SHA-256
  `a27d5aa66ef5637c7ad6dd3e52404eaeea30f7ef55e0b2d505ee552fd2b8f442`.
- `tests/test_qwen_safety_handoff.py`: inactive adapter, native-client mock and
  unchanged default-path contracts.

Profile proposal: `concurrent-qwen-grounding-dev-v1`. Judge tag
`ami-qwen3.5-judge-4k`, digest
`90984e5da191d8978ca235a3125ca6a0dddb4bbe1d14a008a3939cb60c092be4`.
Context 4096, temperature 0.001, completion cap 32, explicit no-thinking request
and zero client retries. Inherited presence penalty 1.5, top-k 20 and top-p 0.95
remain part of the identity. The analyst model remains separately pinned.

The guard config is a deep copy. It preserves the period backstop, topic checks,
strict parser, unchanged-report requirement and output flows. It returns the
existing guard result fields plus internal judge diagnostics. Unexpected
reasoning, inline think tags, tools, missing/non-stop completion metadata or a
second model call fail before acceptance. Responses are observed before NeMo can
strip inline thinking text. No repair or extra judge is introduced.

## Context admission is a hard integration prerequisite

The existing `BoundedTransport` counter is Llama-specific and imports a diagnostic
script. It cannot be reused as evidence that the Qwen judge's full prompt fits.
The prototype therefore requires a trusted `prompt_admission` callback and will
not infer without one. C now supplies a Qwen-specific offline prototype; A must
pin and qualify it before activation or a frozen workflow diagnostic.

Callback input: exact fact-check prompt, `completion_tokens=32`,
`context_limit=4096`. Return a receipt containing `prompt_tokens`,
`reserved_tokens`, `total_tokens`, `model_digest`, `prompt_sha256` and
`tokenizer_sha256`. Counts must be integer, positive where applicable, total must
equal prompt plus reserve, reserve must cover completion and total must fit 4K.
The receipt binds the actual prompt and judge identity. Its structural validity
does not prove the counter is correct: A must pin the real tokenizer/template,
counter implementation and its parity evidence in the qualification contract.
Synthetic counts in unit tests are explicitly test-only. Do not clip full
evidence, reuse Llama counts, return invented counts or disable this requirement.

## Proposed A-owned integration passes

1. Review this profile and context-admission contract, including the requested
   named-model safety review. Keep the adapter inactive during review.
2. Review/pin C's private Qwen counter and package its assets. Establish its native
   tokenizer/renderer parity for the actual runtime, retaining offline boundary,
   Unicode and over-budget checks. No tokenizer/library upgrade is included.
3. Add an explicit qualification-only profile selection to the ledger/compiler
   and `LocalSafety`. Missing/None retains the existing guard exactly. Unknown
   profiles or incomplete identity/policy/counter pins fail before clients/calls.
   A owns the exact field/schema choice; no public API/SQLite change is proposed.
4. For that opt-in profile only, construct a fresh `QwenGroundingGuard` inside the
   admitted child and existing `ModelAccess.guard` call. Preserve current full
   source context and capacity/power evidence-view semantics; do not activate a
   new membership lead or source reduction implicitly.
5. Keep the outer generation `model_snapshot` and its Llama verifier separate
   from `judge_snapshot`. Do not pass Qwen to the hardcoded analyst verifier or
   relabel agent generation as Qwen. The new guard ignores ambient agent routing.
6. Persist judge identity, policy hash, prompt-admission receipt, raw response,
   observed token metadata and error classification in the safety artifact,
   including failures. Obtain partial diagnostics from the guard on exception;
   never treat a mutable diagnostic dict as proof of a guarded revision.
7. Retain one guard budget invocation, zero guard calls for empty claims, existing
   C claim/unit/subtask lineage, clean-child-exit/corpus/attempt fences and exact
   draft/revision binding. A's immutable guard/publication checks still apply.

## Acceptance before actual workflow calls

Pre-review C checks: 37 targeted passes, 35 existing NeMo warnings. They exercise
YES/NO/malformed verdicts, period/topic blocks, before/after identity failure,
reasoning/finish rejection, one-use guards, local-only native factory, source
asset integrity, default Llama selection and missing/foreign/over-budget prompt
admission. No actual model/server request occurred in adapter preparation. A
single initial test failure was an AST-field mistake in the test and is retained
separately; the final tests pass. No full suite, Linux build or integrated runner
success is claimed for this new path.

After A implements the reviewed integration, run focused guard/handoff and owned-
runner checks, including rejection after guarding, stale attempts, exact revision
approval/export and byte-identical cached exports. Then run one combined offline
suite for the integrated revision. Relevant existing tests include
`test_subtask_handoff.py`, `test_subtask_synthesis.py` and
`integration/subtasks/test_subtasks_owned_runner_integration.py`.

Only then freeze real workflow preflights with separate agent/judge identities,
context admission, sources, call/time limits and source-review rules. Obtain a
fresh applicable grant. Seven judge controls do not authorize those calls or the
larger twenty-case pool, and previously inspected facts remain consumed.

## Limits, separate work and human decisions

The adapter is scoped to one owned-process safety check, not a long-lived web
singleton. A broader in-process lifecycle needs client teardown/reuse review.
The source asset sits under src and is covered by Docker's source copy, but no
new image was built. Loopback model access is local-host qualification only;
container/staging connectivity is a separate F/A operational decision.

The owner must approve any active policy/profile change; exact analyst outputs
still require source/wording adjudication. No repeat scoring of technical failures
is requested. Independent usefulness, release SLOs, fresh qualification and
production operation remain unproven. The named-model prototype review is retained
with its four findings and subsequent offline repairs; review of the repaired
integrated revision remains pending. C implementation tests are not that review.


### 8 December 2026 repair continuation

The integrated review's three new defects have offline code repairs and new
regression cases. See [repair status and exact next steps](../../reports/workstream-c/qwen-review-repairs-2026-12-08/report.md).
The initial Python launcher block was sandbox access denial; the existing
Python 3.12.10 installation works with the required tool permission. The repair
report records current validation; previous 2,206 passes predate these repairs. Generation and
activation remain held. No new review delegation is authorized by this note.
