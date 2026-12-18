# AMI 01 · Ollama 0.40.23 compatibility review

18 December 2026 · Static source review · **Recommend a separate offline 0.40.23 candidate. Hold live work.**

The two synthetic Qwen 3.5 render controls have a plausible compatible path on 0.40.23. That conclusion requires the retained local GGUF configuration, one user message, no injected history, tools or media, explicit no-thinking and the exact serialized request. The output limit can now be overridden by a second field. Runner failure handling also changed. The five retained Windows images match this release. No source finding justifies a downgrade for these controls. **Neither existing contract admits 0.40.23.**

## What was compared

| Ollama | Commit in the retained archive | llama.cpp | Regular files | Role |
| --- | --- | --- | ---: | --- |
| [0.40.19](../upstream-comparison/v0.40.19.tar.gz) | `8ae8acb81afba9c3c67adf08190964eb7d1207ef` | b12734 | 1,740 | v8 reference |
| [0.40.22](../upstream-comparison/v0.40.22.tar.gz) | `e6d2dbc2842c67bbb5d5c3fa84139e7c226fe694` | b13085 | 1,928 | Offline candidate |
| [0.40.23](../windows-release-0.40.23-2026-12-18/v0.40.23.tar.gz) | `eaa0a17dfbf61ef062452e45f676c4d8ccc30803` | b13269 | 2,014 | Reviewed target |

[Reproducible comparison](compare.py) · [Hashes, paths, function lines and fixture results](comparison.json) · [Previous review](../upstream-comparison/compatibility-review.md) · [Packet checksums](evidence.sha256)

The comparison checked archive hashes, the 41 previously reviewed paths, all 2,014 target file hashes and the 34 earlier function ranges and digests. The record covers 55 selected paths and 13 additional functions. Of the **original 34**, 31 match across all three releases. The three changes are below. Counts compare regular-file contents by path, with renames counted as removal and addition. This is a focused review of the AMI path. Other changed code was inventoried without comprehensive behavioral review.

| From → to | Added | Removed | Modified |
| --- | ---: | ---: | ---: |
| 0.40.19 → 0.40.22 | 216 | 28 | 244 |
| 0.40.22 → 0.40.23 | 86 | 0 | 152 |
| 0.40.19 → 0.40.23 | 302 | 28 | 316 |

## Three changes relevant to AMI

Line numbers below refer to the retained 0.40.23 source. The comparison record gives corresponding ranges for each version.

1. **Output limit precedence.** In `openai/openai.go` lines 763–770, a positive `max_completion_tokens` now wins over `max_tokens`. Otherwise the old mapping applies. This is the only change inside `FromChatRequest` compared with either baseline. A request containing 32 in the legacy field and 64 in the new one now selects 64. The [render request](../../../../scripts/diagnose_qwen_native_render.py#L90-L92) sends only `max_tokens: 32`. The [render transport](../../../../scripts/diagnose_qwen_native_render.py#L136-L151) and [ordinary judge hook](../../../../src/pilot/subtasks/_qwen_safety.py#L47-L79) compare against the admitted body. Keep both checks. Reject duplicate, additional, renamed or conflicting fields before dispatch, including the modern field when equal, null or nonpositive. Keep strict integer and boolean types. The runner's context-based bound is no substitute for AMI's 32-token ceiling.
2. **Qwen framing.** The sole change within `model/renderers/qwen35.go`'s `Render` is argument iteration via `toolargs.RenderValues` inside the assistant tool-call branch (299–332). The user text branch (285–298) still trims edges and writes the user delimiters. Lines 350–358 still emit the empty thinking block. Registration at `model/renderers/renderer.go` 75–77 enables it. The explicit `none` maps to false at `openai/openai.go` 597–603. Require literal false support because `model/renderers/thinking.go` 34–45 can substitute another value if unsupported. Parser initialization differs from 0.40.19 but matches 0.40.22. With false it selects content mode (`model/parsers/qwen35.go` 67–89). The route edit at 3491–3516 concerns mixed tools and content after completion. No equivalence claim covers assistant history, tools, MLX, multimodal or runner-native templates.
3. **Partial or failed completion.** Even with a nonstreaming client, `llm/llama_server.go` 1751–1756 requests an internal stream. In `Completion`, an error event now fails before normal processing (1891–1897). Both completion and native chat now return an error if the stream ends without a final response, including clean EOF where older code could return nil (1963–1996, 2308). Cancellation takes precedence in the new incomplete-stream helper. Partial content can already have reached a callback (1912–1917). The nonstreaming handler propagates an error instead of accepting buffered text (`server/routes.go` 3029–3076, 3520–3532). Reject partial text, counts or a valid-looking YES/NO followed by failure. Require a successful terminal record before publication. This affects ordinary inference and unexpected fallback. The expected debug path exits earlier.

## Render and count boundaries

`server/routes.go` 2479, 2997–3016 and 3082–3385 still select Ollama rendering for the pinned renderer/parser. Check the actual effective messages because 3725–3743 can prepend stored messages and a system prompt. Scheduling at 3302 and truncation tokenization at `server/prompt.go` 35–73 can load or use a runner before debug returns at 3375–3385, ahead of completion at 3415. A debug POST remains inference-capable.

The [synthetic fixtures](../../qwen-native-render-repair-2026-12-12/fixtures.json) were reconstructed from their saved prompts using the reviewed single-user branch. Both canonical request hashes and both UTF-8 frames match the [0.40.22 offline receipts](../candidate-0.40.22-v1/candidate.json). The second control includes composed and combining characters and Thai text. Preserve its exact bytes. The counts below are retained offline expectations. No new tokenizer, Go renderer, model or upstream test ran.

| Fixture | Reconstructed frame bytes | Prior offline tokens | Including 32 reserved |
| --- | ---: | ---: | ---: |
| qr-p01 | 948 | 207 | 239 |
| qr-p02 | 1,037 | 230 | 262 |

The debug response has no measured token count. `openai/openai.go` 274–284 and 334–363 preserve debug data, one empty choice, null finish reason and zero usage. An omitted zero image count is permitted by `api/types.go` 697–699. Require exact frame bytes, no output, tools or reasoning, and exactly three integer zeros as in the [validator](../../../../scripts/diagnose_qwen_native_render.py#L95-L123). Also reject contradictory error envelopes even with HTTP 200.

For ordinary requests, `llm/llama_server.go` 309–342 and 2776–2778 distinguish completion tokenization with special tokens from the truncation helper. The paths can differ. Lines 1701–1705 and 1925–1933 already include cached tokens in the prompt total. Cache detail is a subset. The external backend revision changed twice. The Ollama archives contain integration code and pins, insufficient to audit the full external engine. Token IDs, BOS handling, truncation, caching, cancellation and numerical behavior still need independent evidence.

## Qualification requirements and owners

| Gate | Evidence still needed before advancement |
| --- | --- |
| C · Separate offline candidate | Freeze 0.40.23 commit, b13269, exact AMD64 asset and image hashes, version-specific renderer, unchanged model, policy, package and tokenizer pins. Recompute both receipts from the original inputs, including token IDs. Use fresh output storage, no worker activation and zero live budgets. The [v8 controller](../../../../scripts/diagnose_qwen_native_render.py#L21) and [counter reference](../../../../src/pilot/subtasks/_qwen_prompt_admission.py#L16-L17) remain at 0.40.19. Do not relabel earlier receipts or fill the 0.40.22 candidate's null hashes. |
| A and C · Admission and failure tests | With fixed responses and blocked networking, reject wrong versions, extra token-limit fields, missing debug flag, false-valued numbers, duplicate keys, injected history, tools, wrong frames, partial/error events, EOF before final, cancellation between events, timeouts, stale claims and late results. Inspect the new upstream cases at `openai/openai_test.go` 65–94 and `llm/llama_server_test.go` 256–353. Test both serialized request paths. Require a stop after the first failure. |
| Owner and A · Release trust and effective runtime | The [release verification](../windows-release-0.40.23-2026-12-18/release-review.md) and [5/5 comparison](../windows-release-0.40.23-2026-12-18/installed-comparison.json) support P1–P2 review. Explicitly decide whether the publisher basis applies to this build given unchecked revocation and unavailable independent build attestation. Identify approved compute libraries. Enforce [P3–P7](../candidate-0.40.22-v1/provenance-acceptance.md) for the actual listener, file and process identity, model, peer, confinement, effective runner and continuity. A disk match cannot identify loaded images. Require enforceable selection before any cold load and observation during the authorized attempt. |
| A and C · Model and routing | Verify `ami-qwen3.5-judge-4k`, the exact [model digest and parameter set](../../../../src/pilot/subtasks/_qwen_judge_identity.py#L9-L15), manifest and selected child, local blobs and effective GGUF qwen35 configuration. Require no remote target or override before metadata access. A plain alias can resolve to a remote-backed model (`server/routes.go` 3111–3126, 3155–3184). Require direct loopback, blocked forwarding and no redirect or proxy. Verify both processes. |
| C · Typed metadata | The [identity helper](../../../../src/pilot/subtasks/_qwen_judge_identity.py#L47-L70) can collapse duplicate parameter names and accept numeric zero as false. Reject both. The 0.40.22 serving-context behavior persists (`server/routes.go` 1877–1892, 1989). Missing or zero is inconclusive. Reject conflicting nonzero values. Require actual integer 4096 residency when loaded. The reported digest may prefer the manifest and the runner label can fall back to metadata (2863–2905). Neither establishes the selected executable. |
| A · Parity binding | The [qualification loader](../../../../src/pilot/subtasks/_qwen_qualification.py#L22-L69) checks a version pattern and nonempty observations. Require the exact reviewed release and build, both distinct fixture identities in order, verified raw origins, matching attempts within each stage and no mixed or repeated evidence. A owns any shared runtime change. |

**Later stages require separate authority.** After offline acceptance and a reviewed confinement plan, a fresh bounded render grant would need to cover serialized pre/post identity checks, possible model loading, unintended generation, hard deadlines and no retries. Retain raw bytes and compare both frames in order. Stop on any discrepancy. Only after both pass should a separate ordinary completion grant measure counts on that same build. Require positive integer prompt totals equal to the freshly frozen counter, completion counts from 0 through 32, consistent totals and valid cache detail. Include uncached and cached coverage under an explicit budget if claiming cache parity. Keep model quality, reviewer acceptance and production readiness separate.

The [consumed v8 attempt](../../qwen-native-render-repair-2026-12-12/render-execution-handoff.md) remains failed on qr-p01 with qr-p02 unattempted. [V1](../version-only-v1/result.json) is closed. This review made no server requests, installation reads, environment changes or edits to historical records. It provides no runtime result or new grant.
