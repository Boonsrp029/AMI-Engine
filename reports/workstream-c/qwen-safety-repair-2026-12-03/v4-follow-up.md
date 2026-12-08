# Follow-up to the authorized v3 Astra review

Date: 3 December 2026. Status: C offline repairs completed, profile inactive,
quality Goal active and incomplete. The single v3 review allowance is closed.

## Retained review and reproduction

`astra-review-v3.md` preserves the delegated review. Astra verified all 21 frozen
file hashes and confirmed prototype repairs for the original four findings.
It identified three additional issues. Seven failing regressions reproduce them
in `v3-review-regressions-before.xml`. The original review snapshot, counter
fixtures and previous test results remain unchanged.

## Repairs

| Finding | Current behavior | Validation |
|---|---|---|
| Reserved chat tokens in source/report data | All 33 reserved CONTROL/USER_DEFINED strings from the pinned Qwen asset are rejected before counter framing. The guard checks original report/evidence before model or metadata access and keeps the complete original inputs plus reason in failure diagnostics. Nothing is stripped or converted into an abstention. | Both fields tested with role, tool and thinking markers; all 33 tokens tested at admission. Zero-call assertions. |
| Wire request not bound to counted request | Native request hook checks the exact admitted model, one user message, temperature, integer completion cap and disabled thinking. Additional fields, duplicate JSON keys and unsupported messages/options fail before transmission. Fixed local URL, no credentials/proxies/redirects/retries remain enforced. | Tools, additional messages, changed reasoning, streaming, response format and floating completion cap rejected before mocked transport. |
| Failure skips post-call identity evidence | Any started request gets a bounded post-call identity attempt. If that also fails, diagnostics record its error type without replacing the primary error. | Invalid completion and transport failure, each with successful/failed post-check. |

The private counter version is `qwen35-single-user-no-tools-no-think-v2`.
No public API, SQLite schema, active policy, model settings, sequential guard or
A-owned runner/ledger/store was changed. Full failed-input diagnostics belong to
the same protected evidence boundary; A must persist them without exposing a
failed report as an approved brief.

## Offline evidence

`v3-repair-targeted.xml`: initial focused follow-up, 46 passed. Final affected
suite in `v4-counter-and-safety-final.xml`: **134 passed**, 67 existing NeMo
deprecation warnings, 25.70 seconds, terminal exit 0. Includes the counter,
bounded asset reader, repaired adapter and existing default grounding tests.
No broad integrated suite, container rebuild, remote CI or actual inference is
claimed for the inactive path.

`counter-v4-replay.json` explicitly reuses saved independent BPE IDs from the
previous 35-case comparison: **34 ordinary inputs still match**, and **one input
containing a role marker is rejected as required by the new input policy**.
The old 35/35 mechanical comparison is unchanged, not regraded as a new run.
Neither comparison establishes installed-Ollama tokenizer/renderer parity.

Root implementation tests use mocked services/fixed responses. Astra performed
static inspection only. Across this review/follow-up there were zero AMI model
calls, server requests, model loads, retries, policy activations or new analyst
outputs. No numerical human ratings or source acceptance are inferred.

## A-owned next step and remaining gates

A reviews the C callback and integrates an explicit qualification-only profile.
Its frozen contract must enforce the expected asset, metadata, counter version,
renderer and framed-prompt provenance; C's generic boundary alone only validates
the original structural receipt fields. Preserve separate analyst/judge identity,
complete source context, one guard budget, zero guard calls for empty claims,
durable failure diagnostics, claim/unit/subtask lineage and exact guarded revision.

Actual installed tokenizer/renderer parity, packaged assets and combined-revision
offline checks remain required. The later repairs have not received another
independent Astra review; the required final integration review must cover them.
Owner approval of active policy and a concrete bounded inference grant must
precede actual workflow diagnostics. All earlier inference allowances are closed.

No human source scoring is required for these technical failures. Later actual
assessable outputs require owner source/wording adjudication, with approval/export
only for the exact stored revision. Goal completion remains unproven.
