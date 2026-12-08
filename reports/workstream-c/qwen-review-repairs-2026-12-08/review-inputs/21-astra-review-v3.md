# Authorized GPT-6.2 Astra static review — frozen v3

Manifest SHA-256: `50462e7a45e77f1480ab8d7f70be00f15b69210f322cc5de3c3200ef6add5cc1`.
User grant: “Authorize one Astra v3 snapshot review.” One read-only reviewer,
`/root/qwen_safety_review_v3`, completed. No edits, tests or model/server calls.
The review below is preserved as received; line numbers address frozen v3 files.

**Ready for Workstream A's design review. Keep activation blocked.** I verified
the supplied manifest SHA-256 and all 21 snapshot file sizes and hashes. The four
original Astra findings have repairs at the prototype level. The adapter compares
NeMo's prompt against an independent rendering of the complete report, evidence
and pinned policy. It checks the resident digest and exact integer context of
4,096, requires one observed strict affirmative verdict for acceptance, and
constructs a local-only HTTP client with environment routing, redirects and
retries disabled. The retained native-client tests exercise that construction
path with a mocked transport. The sequential constructor retains its existing
model selection. (`_qwen_safety.py:33–65,108–138,164–187`,
`_qwen_judge_identity.py:34–50`, `tests/test_qwen_safety_handoff.py:147–157,336–389`.)

## New actionable findings

**P1 — User data can introduce chat control tokens inside the admitted frame.**
The renderer inserts the complete prompt verbatim, then the counter recognizes
control tokens throughout the resulting string. The frozen `labels` case contains
a literal role-opening marker in source data and records three role-opening token
IDs where the outer frame contributes two. The counter therefore admits inputs
outside its intended single-user structure. Reject reserved framing markers in
report or evidence before any call, preserve the original inputs in the failure
record, and cover both fields with zero-call regressions. Whether the installed
runtime would act on an embedded marker remains unverified.
(`_qwen_prompt_admission.py:25–29,45–60,82–95`,
`counter-offline-comparison.json:200`.)

**P2 — The final HTTP request is checked for destination but only partially
checked for shape.** The production request hook checks URL, method and
authorization. The mocked transport asserts the expected messages and several
settings, but would accept an additional `tools` field. Such a request could
select a different renderer path from the one counted. Bind the serialized
request to the admitted message, model and supported options immediately before
transmission. Add negative tests for additional tools, messages and rendering
options. No unexpected field was observed in the retained evidence.
(`_qwen_safety.py:53–65,108–127`,
`tests/test_qwen_safety_handoff.py:349–362`.)

**P2 — A started call can lose its post-call identity evidence on failure.**
If the superclass raises after a provider request starts, execution skips the
second identity check. The `finally` block records calls and observations only.
Acceptance remains blocked, but the failure record cannot distinguish resident
drift from an unobserved resident. Record a bounded post-call check on that path,
preserving the original error if the identity check also fails. Cover a transport
or invalid-completion failure after request start.
(`_qwen_safety.py:125–137,174–194`,
`tests/test_qwen_safety_handoff.py:125–134,378–387`.)

## Other observations and known gates

The counter uses the extracted merge order, Qwen35 split pattern and byte-level
pre-tokenization, registers control and user-defined tokens, excludes unused
entries and reserves 32 output tokens within 4,096. The extractor checks the
metadata section across two reads. The callback verifies supplied asset and
metadata pins and emits raw/framed prompt hashes, counter version and renderer
reference. The receiving boundary accepts a structurally valid receipt with any
well-formed tokenizer hash and omits checks on the newer provenance fields. A
should enforce its frozen expected pins and receipt fields at integration, as
the handoff already anticipates. (`_qwen_prompt_admission.py:32–96`,
`prepare_qwen_counter_assets.py:20–45`, `_qwen_safety.py:115–125`,
`c-qwen-safety-handoff.md:113–142`.)

The retained XML records **85 offline passes**. All **35** saved pairs of token-ID
sequences agree. Installed Ollama version and native renderer/tokenizer parity,
A's runner and ledger integration, combined-revision validation, owner policy
approval, separately authorized generation and human adjudication remain open.
This review used frozen files only and ran no tests or inference.
