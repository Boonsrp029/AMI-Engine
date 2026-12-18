# Ollama runtime identity after v8

**Proposal V1 · 17 December 2026 · Awaiting separate authorization**

Determine whether the local endpoint currently reports exactly `0.40.19`.
Record the observed version even on mismatch, then stop. This proposal grants
no server access and creates no live allowance.

## Why one request is sufficient

The [v8 handoff](../qwen-native-render-repair-2026-12-12/render-execution-handoff.md),
[trace](../qwen-native-render-repair-2026-12-12/native-observations-v1/qr-p01.http.jsonl),
[result](../qwen-native-render-repair-2026-12-12/native-observations-v1/qr-p01.result.json)
and [summary](../qwen-native-render-repair-2026-12-12/native-observations-v1/summary.json)
show one completed version request, a `ValueError` and zero render POSTs.
The consumed v8 grant stays closed. **qr-p01 failed. qr-p02 remains unattempted.**

[CaseHTTP and the worker](../../../scripts/diagnose_qwen_native_render.py#L149)
record the response digest after HTTP 200 and JSON parsing. The
[identity check](../../../src/pilot/subtasks/_qwen_judge_identity.py#L47)
compares the version before requesting tags. A missing or unequal version
would explain this stop. The historical value was never retained. The
[pinned GET handler](../qwen-native-render-preflight-2026-12-08/references/routes.go#L2404)
returns the version directly, so the full identity check and render controller
are unnecessary and exceed this scope.

## Proposed one-use allowance

| Limit | Bound |
| --- | --- |
| Destination | One bodyless `GET http://localhost:11434/api/version` on the same machine. Keep the original Host header. |
| Transport | One direct loopback connection attempt. Resolve localhost locally, require exclusively loopback results and select one address before connecting. No fallback address, proxy, redirect, automatic retry, credentials, cookies or preliminary probe. |
| Time | One monotonic 10-second wall limit from worker start through closure, including at most 3 seconds to connect. Stop network work by second 8, reserving 2 seconds for local cleanup. No deadline resets. |
| Body | Request identity encoding. Accept only an uncompressed HTTP 200 JSON response of at most 1,024 body bytes. Reject declared oversize immediately. For streamed data, read at most 1,025 bytes including one overflow detection byte. |
| Other activity | Zero other requests, POSTs, models loaded, warmups, retries, inference calls or generated tokens budgeted. No tags, show, ps, render, analyst, NeMo, hosted services or Databricks. No service start, restart, installation or configuration changes. |

## Execution procedure only after a fresh grant

1. **Admit offline.** Require a new explicit user message covering this V1
   scope and budget. Check shared five-hour usage first. At 85% used, pause
   and save progress. Disclose unavailable usage. Recheck the proposal hash
   against the authorized copy, the [v8 contract](../qwen-native-render-repair-2026-12-12/contract-v8.json),
   its 17 input hashes and the preservation records below. Stop before
   connecting on any discrepancy or if the transport limits cannot be enforced.
2. **Claim once.** Use a standalone standard-library client with no project
   imports. Exclusively create a new sibling directory `version-only-v1/`
   beside this proposal. Record the exact authorization reference, scope,
   proposal SHA-256, UTC start and unique attempt ID in a create-only claim
   before network access. Existing claim or directory means stop. Once
   claimed, even a timeout, interruption or zero-request failure closes the
   allowance. Never reuse `render-grant.json` or a v8 case ID.
3. **Observe once.** Apply the bounds above. Require complete strict UTF-8
   JSON with a single top-level field named `version`. Reject duplicate
   keys, trailing data, non-string values and malformed or empty versions.
   For this diagnostic, accept only a full match of
   `[0-9]+\.[0-9]+\.[0-9]+(?:[-+][0-9A-Za-z.+-]+)?` up to 64 characters.
   Compare the decoded string literally, without trimming, coercion or
   prefix matching. An unfamiliar format is inconclusive.
4. **Retain and close.** Write one create-only `result.json` in the new
   directory with the claim hash, UTC finish, elapsed time, selected loopback
   address, method/path, attempt and request counts, HTTP status, byte count,
   SHA-256 of the complete body if available, expected version, exact valid
   observed version or null, outcome and bounded error category. Record
   whether the complete digest matches the v8 trace, or unknown if incomplete.
   Never store arbitrary error bodies, headers or exception text. If interrupted,
   preserve the claim and treat missing or incomplete evidence as inconclusive.
   Do not publish a late success. Recheck preservation offline.

## Decision after the single attempt

| Outcome | Action |
| --- | --- |
| Exact match | Report current version agreement only. Leave the v8 failure intact. Any new render attempt needs separate review and authorization. |
| Different valid version | Report both strings. Hold rendering and propose restoration of the pinned environment or separate review of a new runtime baseline. Make no changes. |
| Unavailable, malformed, over budget or incomplete | Report the specific failure category and unknown version where applicable. Stop without retry. |

The historical response SHA-256 was
`2ff6bcb0bf3d898126c6f0399142aa274dfa4402931cf245209d317789cf4874`.
An equal digest would support identical response bytes. A different digest
alone cannot distinguish formatting changes from a version change. Keep any
new observation dated separately. No outcome verifies the historical server
installation, model digest, native framing, token counts, quality or readiness.

## Preservation records

Offline checks on 17 December matched all 17 file pins. Keep the four package
pins and all source, dependency, fixture and evidence files unchanged.

| Record | SHA-256 |
| --- | --- |
| Canonical v8 contract excluding its self-hash | `ab41ece477fa083908deff8e96cd69a9f164dbd05b5c90e958e868a905d095e8` |
| Original contract file bytes | `2431a25fb45088347a72935c90441222cb50ba3a8b6c54229690dfdc85c5586a` |
| Consumed grant file | `be2967fbb55b10b9daf2083372da915cd0877b1ba7cc1ccea064f6f45164a8f3` |
| Handoff file | `f2adac153dd135d3717041bb0b5537c907466d51b863a9cdfb4e31fb02735976` |
| Nine original `native-observations-v1/` files together | `1bd6859d2166fe5dc9f862817f948eab70080f6e3fa0cb5ebbbd5ad9501baa02` |

The last digest covers a compact UTF-8 JSON array of pairs
`[filename, lowercase_file_sha256]` sorted by filename, without a trailing newline.

## Optional authorization wording for a future user message

> Authorize AMI version-only V1 once under the 17 December 2026 proposal.
> Allow one local GET /api/version on localhost:11434 within 10 seconds,
> with the stated body limit and local evidence capture only. No retries,
> other server access, model loading, rendering, generation or environment changes.

Quoted wording in this document carries no authorization.
