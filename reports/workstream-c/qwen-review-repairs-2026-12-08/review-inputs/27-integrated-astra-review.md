# Authorized integrated Astra review — 3 December 2026

Reviewer: GPT-6.2 Astra, task `/root/integrated_qwen_review`, read-only.
User grant: “Authorize one integrated Astra snapshot review.”
Manifest SHA-256:
`908cba8bb1c1e135897cc8b1b4f7ea8bd3b76f286535679dd27072e882336191`.
The single review is complete. No tests, edits or model/server access were
performed by the reviewer. Findings below are preserved as received. Line
references address frozen snapshot filenames, not subsequent repaired files.

**Ready to prepare offline fixes and the qualification protocol. Hold the
execution freeze and activation.** I verified the supplied manifest SHA-256 and
all 27 snapshot file sizes and hashes. I found three actionable defects.

1. **P1 — The safety callback can judge and record the wrong case.** Admission
   checks the judge contract and analyst snapshot, but never compares
   `safety.case_id`, `safety.output`, or `safety.query` with the admitted case,
   ledger directory, and plan query. Reusing a callback from another case can
   therefore write a passing artifact under the wrong case and supply the wrong
   question to the rails or excerpt selector. The admitted run can still reach
   `needs_review`. Bind those values before Store creation, preferably by deriving
   them from the admitted case. Test each mismatch with zero model calls and no
   misplaced artifact. (`01-qualification_runner.py:81–95,153–172`;
   `03-_qwen_qualification.py:100–105,128,146`;
   `11-test_qwen_qualification_integration.py:237–256`.)

2. **P2 — A partial frozen judge contract can silently take the generic callback
   path.** For a callback other than `LocalSafety`, the entry point checks only
   `judge_profile`. A ledger containing `judge_contract` with an absent or null
   profile therefore proceeds with the supplied callback. The ledger can hash
   that malformed combination successfully. Validate the field pair independently
   of callback type before Store creation. Preserve the generic path when both
   fields are absent or null. Cover the contract-only case with a fixed callback
   and verify zero calls. (`01-qualification_runner.py:153–158`;
   `02-qualification.py:28–50`; `15-qwen-qualification-profile.md:9–12`.)

3. **P2 — A positive verdict survives an observed token-count contradiction.**
   The guard records response usage but excludes it from its acceptance check.
   The frozen positive test exhibits the issue directly: the counter admits
   100 prompt tokens, the response reports 10 input tokens, and the guard passes.
   A comparable count discrepancy on a qualification request would leave an
   affirmative safety artifact despite conflicting evidence about what the judge
   processed. Define which provider usage values are comparable, reject confirmed
   discrepancies, and distinguish unavailable usage in diagnostics. The installed
   framework's missing-value conventions remain unverified.
   (`04-_qwen_safety.py:138–160,213–221`;
   `13-test_qwen_safety_handoff.py:33–48,71–72`.)

The three Astra v3 findings have corresponding repairs in this snapshot. Reserved
control markers are rejected in report and evidence, the final HTTP hook compares
the complete bound payload, and a started judge call receives a post-failure
identity check that preserves the primary error. The integrated callback also
verifies receipt provenance. The owned runner retains its deadline, attempt
fencing, and exact-content check before saving a reviewable draft.
(`04-_qwen_safety.py:62–78,198–211,222–235`;
`03-_qwen_qualification.py:79–89`; `09-runner.py:73–85,159–180`.)

The full Windows XML records **2,206 passes** with zero failures, errors, or skips.
The retained validation record reports **176 targeted passes** and a clean
dependency check. This static review ran no tests or inference. The seven
historical token-total matches are replay evidence. Current native
framing/tokenization evidence with verified origin, packaged connectivity, policy
approval, separately authorized generation, and human adjudication remain open.

## Disposition at save point

All three new findings are unresolved. The implementation exists and offline tests
pass, but integrated review acceptance has not passed. No source repair was made
after receiving this report because shared five-hour usage reached 90%.
