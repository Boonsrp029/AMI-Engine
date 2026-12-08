# Proposed final integrated offline safety review

The owner's current grant authorized implementation and offline validation with
no extra agents. That work is complete. This packet requests a separate single
read-only GPT-6.2 Astra review, as required by the standing Goal's safety-review
direction and explicit-delegation rule. It does not authorize that review itself.

## Exact frozen input

Use `final-review-manifest-v2.json`, SHA-256
`908cba8bb1c1e135897cc8b1b4f7ea8bd3b76f286535679dd27072e882336191`.
It lists 27 frozen inputs under `final-review-inputs/`. README/readiness entries
are explicitly labeled excerpts. The older 25-file manifest is an unexecuted
draft; the v2 manifest is the proposed review input. Check each snapshot hash.
Parse large tokenizer JSON and test XML as data; do not dump them into context.

## Proposed one-review scope

- One GPT-6.2 Astra reviewer, read-only, using this snapshot instead of a Git
  worktree. No implementation ownership, source edit or additional agent.
- Concise report, target at most 800 words, prioritized actionable findings with
  file/line references and consequences. Identify newly found defects separately
  from known unresolved runtime/quality gates.
- Inspect frozen profile/ledger binding, mutation resistance, separate analyst
  and judge identities, runtime-evidence validation, expected receipt pins,
  complete prompt/wire request binding, reserved-token handling, failure artifacts,
  cleanup/error precedence, inherited process/revision fences and default
  compatibility. Compare the old v3 findings with their follow-up repairs.
- Static artifact/source inspection only. No tests, source imports, model/server
  access, AMI generation, model loading, Ragas, Databricks, hosted inference,
  commits, pushes, activation, deployment or access outside the snapshot/manifest.

## Evidence and limits

The integrated Windows offline suite passes 2,206 tests. Targeted integration
passes 176, including a real owned process with child-local service doubles.
Dependencies are consistent and unchanged. All 8,750 protected tracked files
outside the six intended tracked changes remain byte-identical; the owner CSV
and four approved exports were additionally checked against historical hashes.

No actual current-runtime parity report or new generation exists. Seven
historical count matches are a saved-data replay, not current-runtime or
model-quality qualification. Runtime evidence has a trusted-operator origin
boundary: consistency/hash validation cannot prove that measurements occurred.
The application still defaults to the original workflow. Static review must not
be presented as activation approval, human acceptance or production readiness.
