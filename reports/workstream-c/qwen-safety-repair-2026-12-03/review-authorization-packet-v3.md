# Proposed read-only Astra review of C's inactive Qwen counter and safety repair

This is a concrete request for one delegated review, not an execution grant.
The previous one-review grant ended with the retained v2 Astra assessment.

## Frozen inputs

`review-manifest-v3.json`, SHA-256
`50462e7a45e77f1480ab8d7f70be00f15b69210f322cc5de3c3200ef6add5cc1`,
lists **21 files** copied under `review-v3-snapshot/`. Each copy has a recorded
source and snapshot hash. Review the copies only. Large tokenizer arrays may be
parsed/hashed, but must not be dumped into model context. The snapshot contains
the C counter, repaired guard/helper/policy, extraction tools, relevant tests,
85-test result, 35-case offline comparison, asset provenance, current guidance,
default guard reference and original Astra findings.

## Exact proposed delegation

- One GPT-6.2 Astra reviewer, read-only, using this frozen snapshot instead of a
  Git worktree. No implementation/file ownership is delegated.
- At most one concise review, target 800 words or fewer, with priority, source
  locator, consequence and recommended next action for actionable findings.
- Verify prompt/report/evidence binding, observed-verdict acceptance, resident
  identity/context handling, actual local-client constraints, tokenizer special
  tokens/merges/splitting, complete request framing, asset pinning, context-limit
  boundaries, receipt provenance and unchanged sequential behavior.
- Explicitly distinguish code defects from known unresolved native-runtime parity,
  A integration, activation approval and actual-generation quality gates.
- No edits, tests requiring model/server access, AMI generation, model loading,
  hosted inference, Ragas, Databricks, new agents, commits, publication or activation.
  No access outside the manifest/snapshot. Static/offline artifact inspection only.
- A remains runner/ledger/store/shared integration owner. C's callback is inactive.
  This is prototype review; final integrated review remains a separate gate.

The active Goal requests Astra for safety-sensitive review; repository AGENTS.md
requires an explicit applicable delegation instruction. This packet asks for that
single review only. All inference allowances remain closed.
