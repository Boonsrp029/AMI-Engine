# Authorized Astra repair review — 8 December 2026

Reviewer: GPT-6.2 Astra, `/root/qwen_repair_review`, one read-only static review.
User grant: “Authorize one Astra repair review.” This single review is complete.
Manifest SHA-256: bf4d5a5a0ec0f3bc8c5a0e7697894ed8276c9e94a53a23c4ab2bde5690a16c2c.
No edits, tests, model/server access, activation or further delegation were performed
by the reviewer. Findings below are preserved as received.

**Ready to prepare the qualification protocol.** The prior P1 case-binding defect and both P2 acceptance defects are closed in the frozen source. One diagnostic gap remains.

**P3 — A malformed native count can fail before its value is recorded.** With `{"prompt_tokens": null, "completion_tokens": 2}` and no `total_tokens`, the installed parser evaluates `None + 2` before returning a response. The request fails closed, but the safety artifact cannot retain the raw count or an `invalid` comparison. The malformed-count test constructs `UsageInfo` directly and misses this path. Narrow the documentation’s retention guarantee to parsed responses, or capture the malformed count before SDK parsing and add this native-parser fixture. Frozen locations are `38-openai_chat.py:235–242`, `04-_qwen_safety.py:152–173`, and `15-qwen-qualification-profile.md:124–129`.

The admission path checks the frozen judge pair independently of callback type and binds `LocalSafety` to the case ID, exact plan query and resolved ledger directory before identity access or Store creation. Both absent/null fields preserve the generic path. Parsed positive input counts must match admission, including cached tokens. Missing usage and parser-default zero can accompany a passing verdict, but the artifact records `unavailable`. Such a verdict provides no per-call count corroboration. The focused changes preserve sequential entry points and exact-revision controls.

I verified the supplied manifest digest, all 40 snapshot hashes, and the XML summaries of 115 targeted and 2,231 full Windows offline passes with zero failures, errors or skips. The frozen packet identifies the prior manifest by digest but does not include its four individual pre-repair source hashes for independent baseline comparison. This review ran no tests or inference. Current-origin native parity, packaged connectivity, policy acceptance, separately authorized generation and actual-output adjudication remain open. No human approval or export occurred.
