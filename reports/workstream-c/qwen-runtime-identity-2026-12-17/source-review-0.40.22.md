# Ollama 0.40.22 compatibility review against the 0.40.19 pins

17 December 2026 · Offline review · **Hold for source evidence**

**Confirmed incompatibility:** the [V1 observation](version-only-v1/result.json) reports `0.40.22`, while the [v8 controller](../../../scripts/diagnose_qwen_native_render.py#L21) requires `0.40.19`. The [identity check](../../../src/pilot/subtasks/_qwen_judge_identity.py#L47) rejects an unequal version before tags, model details or rendering. The matching response hash in the [original trace](../qwen-native-render-repair-2026-12-12/native-observations-v1/qr-p01.http.jsonl) supports this explanation. The old trace does not contain the version text.

**Behavioral compatibility remains unknown.** Five of five 0.40.19 references matched their recorded lengths and SHA-256 digests. Zero of five corresponding 0.40.22 files were available for comparison. Searches of accessible workspace files, local Git records and common local source/archive locations found no candidate snapshot. Some temporary and test-cache directories were inaccessible. The owner confirmed no local copy. No remote acquisition was attempted. No specific upstream change, equivalence or regression can be attributed to 0.40.22 from these materials.

Keep both grants closed. The [v8 outcome](../qwen-native-render-repair-2026-12-12/render-execution-handoff.md) stays one failed case, zero render POSTs and one unattempted case. A version mismatch does not measure rendering quality.

## What must be compared

The [source manifest](../qwen-native-render-preflight-2026-12-08/reference-manifest.json) maps retained filenames to upstream paths. Each candidate entry below is **unverified**. The last column specifies the evidence needed to resolve it.

| Upstream file | Pinned 0.40.19 behavior | Required 0.40.22 comparison |
| --- | --- | --- |
| [api/types.go](../qwen-native-render-preflight-2026-12-08/references/api-types.go#L165) | The chat request carries the debug flag. Debug data contains the rendered string and an optional image count. Prompt and cached counts are distinct fields at lines 678–689. | Trace field names, types, defaults and omission rules through actual serialization. Reject an absent or ignored flag and an ambiguous frame. |
| [middleware/openai.go](../qwen-native-render-preflight-2026-12-08/references/middleware-openai.go#L449) | The middleware converts and re-encodes the request. The nonstreaming writer uses `ToChatCompletion` at lines 168–174. | Confirm the same request and response transformations, nonstreaming behavior and error handling. Exclude alternate handlers and automatic follow-up calls. |
| [openai/openai.go](../qwen-native-render-preflight-2026-12-08/references/openai.go#L587) | `none` becomes explicit false. Lines 753–815 map the output cap and temperature and forward thinking and debug state. Lines 264–273 and 324–353 convert usage, message, finish reason and debug data. | Follow `max_tokens=32` to the effective runner limit and `temperature=0.001` to model options. Verify no-thinking, no tools, exact response types, zero debug usage and ordinary count semantics. |
| [server/routes.go](../qwen-native-render-preflight-2026-12-08/references/routes.go#L2446) | The chat route includes cloud forwarding middleware. Model selection and remote handling precede local scheduling. The local route branches by rendering mode. | Prove local-only routing for this exact alias, digest and configuration. Trace both the selected mode and its debug return before generation. Do not send a probe to discover whether the flag works. |
| [model/renderers/qwen35.go](../qwen-native-render-preflight-2026-12-08/references/qwen35.go#L286) | User content is trimmed and wrapped in role tags. Lines 349–356 conditionally emit an empty thinking block with the assistant prefix. | Establish the selected constructor, flags, token boundaries, trimming, newlines and no-thinking prefill. Include the registry and helper dependencies even if this file is byte-identical. |

## Findings that affect the qualification decision

### The selected path matters

The [retained model configuration](../qwen-safety-repair-2026-12-03/prompt-assets-v2.json) names `qwen3.5` for both renderer and parser. Under [0.40.19 dispatch](../qwen-native-render-preflight-2026-12-08/references/routes.go#L2960), either nonempty field selects Ollama-rendered chat if the model loads with that configuration. The two branches have different sources of frame bytes.

- **Expected path.** After thinking resolution and runner scheduling, [lines 3298–3342](../qwen-native-render-preflight-2026-12-08/references/routes.go#L3298) process tools, prepare the prompt via `chatPrompt` with the tokenizer, and return debug data before `r.Completion` at line 3372. Scheduling has already occurred. Render-only execution can load a model.
- **Alternate path.** [Lines 3499–3550](../qwen-native-render-preflight-2026-12-08/references/routes.go#L3499) prepare the native request and call `ApplyChatTemplate` before the debug return, bypassing `r.Chat`. A change to this path would need its own template and truncation review. The name “native render” in AMI does not establish which branch ran.

Trace [model-supplied messages and system text](../qwen-native-render-preflight-2026-12-08/references/routes.go#L3680), renderer registration, `ResolveThinking`, `chatPrompt`, truncation and tokenizer implementation in both revisions. The five pinned files do not contain all these definitions. The 0.40.19 [renderer](../qwen-native-render-preflight-2026-12-08/references/qwen35.go#L53) shows a constructor for Qwen 3.8. Its settings cannot establish the Qwen 3.5 value of `emitEmptyThinkOnNoThink`. The [earlier inspection](../qwen-safety-repair-2026-12-03/counter-prototype-report.md#L63) cites the registry, but its source is outside the five-file packet.

### Exact frame expectations are reproducible offline

An independent reconstruction using the [AMI whitespace and framing rules](../../../src/pilot/subtasks/_qwen_prompt_admission.py#L19) matched both full [stored fixtures](../qwen-native-render-repair-2026-12-12/fixtures.json), their prompt hashes and their frame hashes. This checks the expected bytes only. No Go renderer or tokenizer was executed.

| Fixture | UTF-8 frame bytes | Expected frame SHA-256 | Stored offline tokens |
| --- | ---: | --- | ---: |
| qr-p01 | 948 | `96a8e3b6c80673092802971175fe38c220b8979adc3cc5b1c3eb1b6d2afcaade` | 207 |
| qr-p02 | 1,037 | `ad3cddd5fec8e420640edbfe18d1e26e9b5afe61c90a1de7e5196b7c6c6afaa7` | 230 |

The expected suffix after the user end marker is `\n<|im_start|>assistant\n<think>\n\n</think>\n\n`. Compare bytes without normalization, including the Unicode case. Investigate any change before creating new receipts. Never change expectations merely to match an observed answer.

### A valid frame does not establish a measured count

The [AMI validator](../../../scripts/diagnose_qwen_native_render.py#L95) requires one empty reply with empty role and content, null finish reason, no generated reasoning or tools, and exactly three integer zero usage fields. A newly present cached-token detail would fail this shape even if zero. This is a compatibility check to perform, not an observed 0.40.22 change.

For ordinary generation, [runner metrics](../qwen-native-render-preflight-2026-12-08/references/routes.go#L3393) feed [OpenAI usage](../qwen-native-render-preflight-2026-12-08/references/openai.go#L264). The latter forwards prompt count and optionally reports cached tokens separately. Review how the selected runner counts special tokens, truncation and cache hits before comparing results. Never adjust cached counts to force agreement.

## Evidence required to advance

1. **Acquire source separately.** The smallest useful next step is an explicitly authorized, read-only acquisition of official upstream source with no local Ollama access. Resolve each tag to an immutable commit, retain origin, archive digest and per-file hashes, and verify the five baseline files against the existing pins. Include both revisions of the renderer registry, thinking resolution, routing and forwarding helpers, prompt builder, parser, tokenizer, runner and usage producers. Follow moved definitions and record any external dependency revisions. Keep new material in a separate directory. No installation, build or executable download is needed for that comparison.
2. **Record the actual diff.** For each path above record both hashes, changed symbols and lines, reachability for the pinned judge and required regression checks. Resolve any uncertainty about local routing, debug early return or output bounds before a live request. Link the candidate to trusted build provenance and, separately, verify the identity of the serving process. A source tag and a response string alone cannot do that.
3. **Review a separate candidate offline.** Keep v8 immutable. Workstream C prepares version-specific references, receipts and expected frames. A reviews shared admission and controller changes. Bind one exact runtime, model digest, settings, policy, asset hashes, and both ordered prompts to a new contract. Extend [render checks](../../../tests/test_qwen_native_render.py#L110) and [identity checks](../../../tests/test_qwen_qualification_integration.py#L199) with fixed responses for cross-version mixing, dropped flags, unexpected completion, altered thinking or Unicode framing, invalid usage and identity drift. Require first-failure stop, exclusive claims, deadlines and late-result rejection. Review the frozen candidate before requesting live permission.
4. **Separate future live decisions.** A fresh bounded grant must cover possible model loading and unintended generation for two serialized render observations with before/after identity verification. Only after both pass may a separate reviewed and authorized count diagnostic measure positive integer prompt counts on the same inputs. Preserve raw evidence and exact denominators. The [parity loader](../../../src/pilot/subtasks/_qwen_qualification.py#L39) checks version syntax and a nonempty observation list. Require independent verification of the exact build, two distinct fixture identities and both evidence origins. Follow the remaining [qualification gates](../qwen-qualification-chain-2026-12-12/qualification-chain.md) separately.

**Decision:** retain the [recovery proposal](recovery-proposal.md) and postpone any runtime change. Missing source is an evidence gap, not grounds to downgrade or weaken the pin. No live allowance, source change, dependency change or qualification follows from this review.
