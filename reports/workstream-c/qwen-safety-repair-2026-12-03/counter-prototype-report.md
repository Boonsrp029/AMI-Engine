# Private Qwen admission prototype — offline, 3 December 2026

Status: C implementation and offline validation completed; inactive and not
runtime-qualified. No actual generation, server requests or model loading.

## Ownership clarification

`docs/concurrency/workstream-a.md` assigns the trusted safety callback to C and
runner/shared integration to A. The earlier counter-prerequisites packet assigned
all counter work to A more narrowly than that authoritative table requires.
C now provides a private callback. A still applies integration and qualifies its
usage; no A-owned runtime, ledger, store, API or context gate was changed.

## Implementation and asset identity

- `src/pilot/subtasks/_qwen_prompt_admission.py`: inactive callback for the existing
  `prompt_admission(prompt, completion_tokens=32, context_limit=4096)` interface.
  Asset SHA-256 and originating metadata SHA-256 are required. Qwen identity,
  schema, pre-tokenizer, BOS, renderer, token types, special markers and merges
  are checked before use. It uses the actual extracted merges/token IDs, with
  CONTROL and USER_DEFINED special tokens; UNUSED entries are excluded.
- The request is one text user message, no tools, thinking disabled. Framing uses
  the inspected tagged Qwen renderer's role boundaries and empty think prefill,
  including Go-specific outer whitespace trimming. The token count includes that
  framing and 32 output tokens. Unsupported budgets and over-context inputs fail
  before provider access. No rounding, fabricated counts or evidence clipping.
- Receipts preserve the original raw-prompt hash and add framed-prompt hash,
  tokenizer asset hash, metadata hash, counter version and renderer reference.
- `scripts/prepare_qwen_counter_assets.py` extracts metadata via the bounded reader
  and verifies consistency with the separately inspected section. Tensor data is
  not read. No libraries, model settings or source policy were changed.

Frozen `counter-assets.json`: **7,968,573 bytes**, SHA-256
`20fb2a1d3a643c77afd69a41e936b2d7838a8b33726c67d43695c92e34a5e25d`.
Originating GGUF metadata section SHA-256:
`5d9df24cc135b97ce57d9b8c704fff6c1042f2f4cb6e2786a9233161339f7166`.
Judge digest remains
`90984e5da191d8978ca235a3125ca6a0dddb4bbe1d14a008a3939cb60c092be4`.
The pinned manifest and small config/template blobs were hashed; the full weight
blob was checked by declared size, not rehashed. This limitation remains explicit.

## Validation

`counter-and-safety-final.xml`: **85 passed**, 51 existing NeMo warnings,
13.53 seconds, terminal exit 0. This combines counter, metadata-reader, repaired
adapter and existing default grounding checks. Initial counter/reader run:
25 passes; retained in `counter-prototype-tests.xml`. No full integrated suite
or Linux/container/remote-CI claim is made for this inactive addition.

Synthetic byte-only vocabularies test receipts, Unicode/CRLF, context boundaries
(4095/4096 accepted, 4097 rejected), unsupported settings, asset identity failures,
Go whitespace handling and the callback-to-guard fixed-response path. They are
explicitly not real Qwen token-count evidence.

`counter-offline-comparison.json` separately compares real extracted-asset token
IDs between tokenizers' merge-table BPE and tiktoken's rank-based BPE on 35
synthetic cases. **35/35 match**. Cases include ASCII, Thai, combining marks,
multiline/CRLF, literal special markers, a non-ASCII contraction edge, and 30
seeded mixed-character strings. This is offline agreement between different BPE
implementations using the same assets/specification, not native-runtime parity.

Four previously frozen rendering fixtures agree with the embedded GGUF template.
The [tagged Ollama registry](https://raw.githubusercontent.com/ollama/ollama/v0.40.19/model/renderers/renderer.go)
and [renderer](https://raw.githubusercontent.com/ollama/ollama/v0.40.19/model/renderers/qwen35.go)
describe the inspected framing. The Qwen35 split specification was checked in
[upstream llama.cpp](https://github.com/ggml-org/llama.cpp/blob/master/src/llama-vocab.cpp).
The actual installed server/runner revision and native tokenization were not
queried. No claim that these source references identify that runtime is made.

## Remaining gates

1. Fresh authorized named-model review of this repaired adapter/counter and
   source-bound packet. The earlier Astra review covers the unrepaired v2 only.
2. A pins/validates the actual tokenizer and renderer/runtime parity, packaged
   asset identity, client settings and separate judge/analyst identities. This
   prototype cannot establish that by itself. Do not activate using synthetic
   test receipts or treat offline agreement as actual server verification.
3. A integrates the explicit qualification-only profile and durable diagnostics,
   preserving one guard call, zero for empty claims, complete context, lineage,
   deadlines and exact-revision publication/approval/export controls. Combined
   integrated tests and final integration review follow those changes.
4. Prepare a concrete bounded actual workflow protocol and obtain its separate
   grant before inference. Prior allowances remain closed. Retain failed and
   consumed cases and use predeclared fresh qualification facts.

No human source scoring is needed for this engineering evidence. Active policy
approval and adjudication of later actual analyst outputs remain pending. The
overarching quality Goal remains active and incomplete.
