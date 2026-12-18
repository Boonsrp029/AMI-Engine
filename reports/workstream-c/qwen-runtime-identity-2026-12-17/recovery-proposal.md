# Ollama recovery decision for the AMI Qwen judge

17 December 2026 · Offline proposal only · Rendering remains on hold

**Recommendation — review 0.40.22 first, with no change to the active environment or v8 pins.** The next decision is whether the observed runtime merits a separate qualification candidate. Reviewing evidence first leaves the machine untouched and can end with a documented rejection. Restoring 0.40.19 would reduce the source comparison work, but it would introduce a runtime change before either version has demonstrated native parity. Reserve an isolated 0.40.19 reconstruction for the fallback. Avoid an in-place downgrade.

This is a judgment about the risks of the recovery procedure. The available material establishes neither release's relative security, support status nor compatibility. Neither version is cleared for use by this proposal.

## What the evidence establishes

- The [v8 handoff](../qwen-native-render-repair-2026-12-12/render-execution-handoff.md) and [summary](../qwen-native-render-repair-2026-12-12/native-observations-v1/summary.json) supersede earlier planning language that described the run as pending. One version request preceded the `qr-p01` identity failure. There were zero render POSTs. `qr-p02` remains unattempted in v8.
- The separate [V1 result](version-only-v1/result.json) recorded HTTP 200 and `0.40.22` in 0.172 seconds. The 21-byte response has the same SHA-256 as the [v8 trace](../qwen-native-render-repair-2026-12-12/native-observations-v1/qr-p01.http.jsonl). This strongly supports the same returned version at both observations. V8 retained no version text. Neither observation identifies the serving executable by hash or establishes why the version differed. Both allowances are closed.
- The [reference manifest](../qwen-native-render-preflight-2026-12-08/reference-manifest.json) pins five upstream files for 0.40.19. The [controller](../../../scripts/diagnose_qwen_native_render.py#L49) requires its exact runtime, source hashes, package versions, ordered fixtures and output location. The [counter](../../../src/pilot/subtasks/_qwen_prompt_admission.py#L16) and both [fixture receipts](../qwen-native-render-repair-2026-12-12/fixtures.json) name the 0.40.19 renderer. The [v8 review](../qwen-native-render-repair-2026-12-12/astra-v8-review.md) covered the frozen controller and supervision checks. It cannot establish installed runtime behavior.
- No comparable 0.40.22 reference packet or authenticated 0.40.19 installation artifact was established in this offline review. A 0.40.19 reference does not establish that this host previously ran that build.

## Options under the same acceptance criteria

| Criterion | Restore 0.40.19 in isolation | Review and qualify 0.40.22 |
| --- | --- | --- |
| Change to the host | Requires a separately approved runtime environment, trusted artifact and recovery plan. Shared service replacement could interrupt other users or alter model storage. | Initial comparison requires no runtime changes. Stop if the serving build cannot be identified or changes during qualification. |
| Evidence reusable | Existing source references, counter assumptions and synthetic fixtures provide a starting point. Recheck all pins against the candidate. | Reuse the prompts and controls for comparison. Establish independent source provenance, renderer assumptions, receipts and expected frames. |
| Main uncertainty | Availability, provenance, support and compatibility of an older binary with the host and model assets. | Whether the request still takes the render-only path and whether framing, tokenization, usage reporting or response semantics changed. |
| Work still required | Smaller expected source review if the exact build is trustworthy. Fresh contract, review, rendering and measured counts still required. | Larger initial source review. Any meaningful difference may require a separate implementation decision before live work. Same live evidence requirements. |
| Recovery on failure | Stop the isolated exercise, retain its evidence and verify the original environment and stores are unchanged. | Reject the candidate and retain the findings. With no promotion, no active pin or service needs reverting. |

## Recommended path and stopping rules

1. **Collect evidence for review.** Workstream C would assemble a separate 0.40.22 dossier using trusted supplied artifacts or a later authorized acquisition. Record the release tag, immutable source revision, platform, binary provenance and hashes, and any applicable advisories or support constraints. Establish how the reviewed build will be tied to the process serving the endpoint. A version string alone is insufficient. Missing material keeps the decision open. No download or host inspection is part of this proposal.
2. **Trace the complete request.** Compare the five manifest entries and any changed dependencies, including renderer selection and tokenization. Follow the single-user, text-only, tools-off, reasoning-off request through OpenAI conversion, middleware, scheduling, native rendering, early return and response conversion. Verify that `_debug_render_only` survives conversion and returns the actual frame before generation. Separately trace ordinary prompt usage and cache accounting. Record source locations and hashes for each finding. An ignored flag could turn a render request into a completion. Stop on ambiguity, a missing branch or an unsupported response shape.
3. **Freeze a separate candidate.** If review passes, C proposes candidate-only references, counter identity, fixture receipts and a new contract with an exact runtime pin. A owns any later shared controller, admission or qualification changes. Preserve v8 verbatim. Never broaden the version check, relabel old receipts, accept a version range or mix observations across builds. Document every byte or count difference before deciding whether a separately reviewed counter change is warranted. Keep the judge digest, settings, tokenizer assets, policy, endpoint and dependencies fixed. Handle any required migration separately.
4. **Prove rejection behavior offline before requesting live access.** Use fixed responses and blocked networking. Check both runtime mismatch directions, mixed renderer and receipt identities, drift before and after a case, unsupported debug behavior, unexpected output or usage, malformed counts and frame differences including Unicode. Exercise duplicate claims, lost leases, late completion and first-case failure blocking case two. Recheck the [render tests](../../../tests/test_qwen_native_render.py), [supervision tests](../../../tests/test_render_supervision.py) and [qualification integration](../../../tests/test_qwen_qualification_integration.py). Require a fresh static review of the exact candidate and any changed code. No reviewer contact is authorized here.

**Switch to the fallback** if source review rules out 0.40.22, provenance cannot be established, or supporting it would require weakening safeguards. First require an authenticated, acceptable 0.40.19 build and owner approval for the isolated exercise. Document original service identity, configuration, model inventory, backup and restoration checks. Use a separate host or isolated environment with its own loopback endpoint and private model-store copy. Preserve the existing service, avoid shared writable data and prevent unintended updates or pulls during the exercise. Verify artifact and model identities before proceeding. If isolation, recovery or build trust is unresolved, keep both paths on hold. Replacing the shared installation would be a separate migration decision.

## Gates common to both paths

| Gate | Minimum evidence before advancing |
| --- | --- |
| Fresh admission | New contract hash, new parent directory with its own empty output location, fresh claim and explicit purpose, call, token and time limits. Recheck source, environment and model identities. The original output and grant stay closed. No implicit retries or fallback to another version. |
| Native frames | Only with a new grant covering server access, possible model loading and unintended completion risk. Serialize the two synthetic prompts, stopping on the first failure. Require before/after identity agreement, exact native frame bytes, empty generation and zero usage under the reviewed response contract, clean closure and retained raw evidence. |
| Native counts | Separate reviewed controller and generation grant after both frames pass. Require explicit positive integer native prompt counts equal to the candidate counter for the same prompts, frames, build, digest and settings. The v8 values 207 and 230 are offline expectations only. Reject absent or inconsistent counts. |
| Qualification | Verify the complete two-case roster and both evidence origins before constructing any parity report. The [loader](../../../src/pilot/subtasks/_qwen_qualification.py#L39) checks a version format and a nonempty observation list. Independently enforce the chosen build and complete roster. Continue through the [qualification chain](../qwen-qualification-chain-2026-12-12/qualification-chain.md) under separate grants. Sampled parity leaves judge quality, workflow performance, fresh evaluation, human acceptance and [production readiness](../../../docs/production/readiness.md) open. |

## Preservation record

Offline verification matched all 17 v8 execution inputs, 37 review snapshot files, four dependency manifests and nine original observation files. The [V1 proposal](version-only-proposal.md), [claim](version-only-v1/claim.json) and result remain separate from the failed v8 run. No server access, package or environment changes, tests, rendering or model calls were performed for this document.

| Identity | SHA-256 |
| --- | --- |
| [Canonical v8 contract](../qwen-native-render-repair-2026-12-12/contract-v8.json) | `ab41ece477fa083908deff8e96cd69a9f164dbd05b5c90e958e868a905d095e8` |
| [Review manifest](../qwen-native-render-repair-2026-12-12/review-manifest-v8.json) | `11b8c05077edb817501180c4385e863b66b059d2956ee13059b19ed7d0a4ff1f` |
| V1 claim | `7a3a582b8d7eb8fc73f7f865de21f99589772366f377ee9296e57a0e70b8a981` |
| V1 result | `169b211fd9c8fb905e923885dd249a8fb321c45cc77eeaafedebb137174a9698` |
