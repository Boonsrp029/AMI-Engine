# C-to-A Qwen safety handoff — inactive prototype

Status: C preparation only. A has not activated this profile. No workflow generation,
policy activation, publication, reviewer contact or deployment is authorized here.
A retains ownership of runner, qualification, ledger/store and shared API changes.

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
not infer without one. A must supply and validate a Qwen-specific counter before
activation or a frozen workflow diagnostic.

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
2. Implement and validate the pinned Qwen prompt counter. Package its assets;
   prove exact rendering, boundaries, Unicode and over-budget rejection without
   provider calls. No tokenizer/library upgrade is included.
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

Current C checks: 37 targeted passes, 35 existing NeMo warnings. They exercise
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
production operation remain unproven. Named-model safety/final integration review
is pending; no such review is claimed by the C implementation tests.
