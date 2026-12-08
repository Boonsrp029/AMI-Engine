# Qwen counter prerequisites for A — offline inspection, 3 December 2026

Status: asset preparation completed; runtime counter, A integration and inference
qualification remain incomplete. No generation, server access, model loading,
download, dependency change, policy activation or A-owned edit occurred.

## Newly established local facts

The pinned judge manifest
`90984e5da191d8978ca235a3125ca6a0dddb4bbe1d14a008a3939cb60c092be4`
is available locally. The read-only audit validates that manifest and the small
template/config blobs by their content hashes. It checks the GGUF blob's declared
size and reads only its metadata section, ending at byte **10,942,739**. Tensor
descriptors and tensor data are not read. Weight bytes are not rehashed; manifest
identity and local size do not independently prove weight integrity.

| Asset | Observed value | Consequence for A |
|---|---|---|
| GGUF architecture/pre-tokenizer | `qwen35` / `qwen35` | Existing Llama-specific counting is inapplicable. |
| Vocabulary/token-type arrays | 248,320 entries each | Full vocabulary exists locally; no tokenizer download is established as necessary. |
| Merge array | 247,587 entries | Counter must preserve this model's merge behavior. |
| BOS handling | `add_bos_token=false` | Do not insert a Llama BOS assumption. |
| Manifest template layer | `{{ .Prompt }}` (13 bytes) | This layer alone does not describe the effective chat framing. |
| Hashed runtime configuration | renderer/parser `qwen3.5`, requires `0.30.0` | Inspect/pin the renderer implementation and actual running version. The minimum version is not the current version. |
| Embedded GGUF chat template | 7,756 characters | A candidate template exists locally, with its encoded-value hash recorded. Its equivalence to the installed renderer remains unverified. |

`prompt-assets-v2.json` contains offsets, array counts, metadata hashes, the
embedded template and hashed configuration identity. The original first inventory
`prompt-assets.json` is retained. The v2 change added configuration-blob validation.

## Why raw-text token counts would be insufficient

The tagged [Ollama v0.40.19 renderer registry](https://raw.githubusercontent.com/ollama/ollama/v0.40.19/model/renderers/renderer.go)
selects its Qwen renderer by name. The tagged
[Qwen renderer implementation](https://raw.githubusercontent.com/ollama/ollama/v0.40.19/model/renderers/qwen35.go)
adds role boundaries and a non-thinking assistant prefill for this case. These
sources guide the investigation; the actual running binary/version was not
queried or verified. The pinned local model configuration independently names
this renderer. Do not treat the small template layer as the complete prompt.

The current upstream [llama.cpp tokenizer implementation](https://github.com/ggml-org/llama.cpp/blob/master/src/llama-vocab.cpp)
also distinguishes Qwen35 pre-tokenization, including combining marks and
single-digit splitting. This discovery reference is not a pin for the installed
runner. A must select and verify the applicable runtime revision before claiming
tokenization parity; a generic Qwen2 or Llama count is insufficient evidence.

## Prepared fixtures and validation

`counter-rendering-fixtures.json` freezes four synthetic, non-benchmark inputs:
ASCII, Thai/combining Unicode, multiline/CRLF and source text containing delimiter
or template-like literals. Rendering each with the local GGUF template and
thinking disabled produced the expected single-user framing shape from the
inspected tagged source. This establishes agreement between those offline
representations for these cases. It does not establish runtime or token-count
parity. Expected token counts are deliberately `null`, not invented.

The inventory tool is `scripts/audit_qwen_prompt_assets.py`. Its final reader
checks pass **8 tests**, terminal exit 0, in `asset-reader-final.xml`: exact byte
offset/hash accounting, stopping before tensor data, truncated/unsupported input,
duplicate metadata and bounded reads. These tests do not prove tokenizer quality.
No broad suite was repeated because this preparation does not alter runtime code.

Installed Jinja2/tokenizers/transformers/tiktoken versions were recorded without
changing them. No local Qwen Hugging Face tokenizer cache was found in the
inspected default cache; the available GGUF metadata is the concrete local asset.

## Exact A-owned next pass and acceptance

1. Pin vocabulary, merges, token types, pre-tokenizer implementation, special-token
   handling, actual renderer version/implementation, request settings and asset
   hashes. Keep the analyst model identity separate.
2. Build a Qwen-specific counter for the complete serialized single-user,
   no-tools, no-thinking request. Include framing/prefill and the 32-token output
   reserve. Retain the raw prompt hash required by C's adapter and bind counts to
   the renderer/tokenizer assets in the frozen qualification contract.
3. Verify ordinary text, combining marks, Thai, whitespace, CRLF and literal
   special-token strings. Add independent tokenization and runtime-framing parity
   evidence plus just-below/at/above-context rejection tests. A match between two
   copies of the same implementation is insufficient independent parity proof.
4. Missing assets, unsupported settings or unproved context fit must fail before
   inference; do not substitute synthetic counts or silently truncate evidence.
5. A applies the explicit opt-in runner/ledger integration, persists failed judge
   diagnostics and preserves exact guarded-revision controls. Run integration
   checks on the combined revision and obtain its required safety review.
6. Only then freeze and seek authorization for actual workflow preflights. All
   prior inference allowances remain closed; this artifact grants no calls.

No human numerical scoring or semantic review is needed for these technical
fixtures. Owner policy activation and later actual-output source/wording review
remain separate gates. This packet refines the existing C-to-A handoff; it does
not transfer A's integration/counter ownership or qualify the project.
