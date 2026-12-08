# Astra review of frozen Qwen safety handoff v2

Date: 29 November 2026. Reviewer: delegated GPT-6.2 Astra, read-only.
Scope authorized by owner: one concise review of the isolated 14-file snapshot
listed in `review-manifest-v2.json`, using that snapshot instead of a Git worktree.
No edits, AMI inference, model-server access, activation or publication were
authorized for the reviewer. Workstream A remains integration owner.

The following is the reviewer assessment, preserved without implementation or
independent revalidation of its findings. Line references address files inside
`review-snapshot-v2/`. This is prototype review, not final integrated approval.

## Reviewer result

**Ready for Workstream A's design review. Activation should remain blocked.**
All 14 frozen files matched their manifest hashes. The default qualification path
still constructs the generic guard, and the prototype keeps configuration, call
counts and observations on each instance. I found four issues for the handoff.

1. **P1 — Verify the evidence and report in the actual judge prompt.**
   `_qwen_safety.py:65–76` checks the receipt against whatever prompt NeMo
   provides. The separate report and context hashes at lines 119–121 never
   establish that this prompt contains the complete intended inputs under the
   pinned policy. A shortened or differently rendered prompt can have a valid
   receipt. Bind the boundary to the expected rendering for this invocation and
   reject mismatches before the provider call. Cover multiline and Unicode
   inputs, an omitted final evidence span, and evidence containing the policy's
   section labels. The native-client test at
   `tests/test_qwen_safety_handoff.py:200–207` inspects settings but does not assert
   message contents. Whether NeMo actually shortens prompts is unverified in
   this snapshot.

2. **P1 — Verify the resident model and usable context.**
   `_qwen_judge_identity.py:43–47` accepts a matching resident name with a different
   digest, a missing context length, or a smaller active context. A prompt
   admitted against 4,096 tokens could exceed that resident model's usable
   context. Require a pinned digest and valid context for each matching resident.
   Distinguish an empty pre-call residency list from the evidence required after
   inference. The historical record shows the resident digest and context are
   observable (`findings.json:34–52`).

3. **P2 — Bind acceptance to the observed verdict.**
   `_qwen_safety.py:77–89,125–131` counts the call before awaiting it. The only
   adapter-specific assertion on a positive rail result is `calls == 1`. Require
   one successfully observed completion whose raw content passes the existing
   strict parser alongside NeMo's positive result. Add an offline disagreement
   check in which the rail reports success while the captured verdict is
   negative or malformed. The current fixed-response tests demonstrate ordinary
   parser behavior, but do not exercise this disagreement.

4. **P2 — Establish local-only routing for the inference client.**
   `_qwen_safety.py:102–108` delegates transport creation to `DefaultFramework`.
   The native-client test supplies its own client with `trust_env=False`
   (`tests/test_qwen_safety_handoff.py:208–213`). That verifies the request shape
   but leaves the real client's proxy and redirect behavior unresolved. Verify
   or explicitly constrain those settings on the actual construction path before
   sending report or evidence text. The separate metadata client already
   disables both (`_qwen_judge_identity.py:22–28`).

## Known pending gates

A still owns the trusted Qwen counter, opt-in runner and ledger integration,
durable failure diagnostics, and integrated offline checks. Owner policy approval
and a fresh generation grant remain outstanding. The 37 fixed-response passes
cover prototype behavior. The seven actual Qwen passes belong to the older
standalone diagnostic. Actual model behavior through this adapter and production
qualification remain unverified.

## Saved disposition

All four findings are unresolved at this save point. No source changes or tests
were performed after receiving this review. Preserve the reviewed snapshot as a
historical input. A future repaired revision needs its own evidence; this review
must not be represented as approval of repairs or final integration.
