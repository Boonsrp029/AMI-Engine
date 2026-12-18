# AMI 01 · Installed Windows files compared with Ollama v0.40.22

18 December 2026 · **Hold. None of five installed AMD64 files matches the approved release reference.**

The signed Go metadata in `ollama.exe` reports **v0.40.23**, revision `eaa0a17dfbf61ef062452e45f676c4d8ccc30803`, with `vcs.modified=false`. The reviewed v0.40.22 revision is `e6d2dbc2842c67bbb5d5c3fa84139e7c226fe694`. The common library exports llama.cpp commit prefix `467be7e23` where the reference has `aa16847d7`. No official v0.40.23 package comparison has been made. The runner's release membership remains unverified.

## Decision and evidence

The owner approved the publisher-signature basis for the [retained v0.40.22 release](../windows-release-0.40.22-2026-12-18/release-review.md). The [comparison record](comparison.json) includes the instruction, capture interval, input hashes, exact SHA-256 values, certificate fingerprints, countersigned times and build fields. This decision accepts the release reference with the disclosed limits on revocation and independent source-to-build attestation. It does not extend approval to another build.

The table shows SHA-256 prefixes. The runner and three libraries are under `lib/ollama/`.

| File | Reference bytes | Installed bytes | Reference SHA-256 | Installed SHA-256 |
| --- | ---: | ---: | --- | --- |
| `ollama.exe` | 43405192 | 43924872 | `617acbf66626` | `b91248a9e876` |
| `llama-server.exe` | 23944 | 23944 | `9b6a73dde64a` | `afa7abfd00c3` |
| `libllama.dll` | 4656008 | 4720008 | `4e3334dc74a5` | `21c60e911fb9` |
| `libllama-server-impl.dll` | 3373448 | 3469704 | `433e74091f4d` | `5608a1c5600d` |
| `libllama-common.dll` | 4794248 | 4808584 | `2d4ea7d28c42` | `b72a3fbc39ed` |

All five files had PE machine `0x8664`. Each signed content digest verified against its own file. Each CMS signature and timestamp countersignature verified with the same respective leaf certificates as the [reference](../windows-release-0.40.22-2026-12-18/verification.json). All five signed content digests differ from the reference, including the equal-size runner. The comparison reused the earlier offline trust basis without a fresh chain or revocation check.

The inspection covered the five [expected images](../windows-release-0.40.22-2026-12-18/expected-images.json) in one local PATH installation. Two reads agreed per file. This was a bounded disk observation. It did not enumerate every installation, identify loaded images or prove continuity. The [17 December V1 response](../version-only-v1/result.json) reported 0.40.22 at that time. The current server version and the reason for the difference are unknown.

## A/C handoff

- Under the [acceptance checklist](../candidate-0.40.22-v1/provenance-acceptance.md), the P1 trust decision is recorded for the retained release. P2 has reference hashes for the five images. This installed set fails the comparison. Effective backend selection and compute libraries remain unverified. P3–P7 remain open.
- Keep the [candidate](../candidate-0.40.22-v1/candidate.json) unchanged with null executable hashes and zero budgets. Preserve v8 and consumed attempts. No server, process, model or routing inspection occurred. No Ollama file was executed or changed.
- If pursuing the installed build, obtain separate authorization for official v0.40.23 source and AMD64 release acquisition, compare the signed files to this observation, and review the changed backend and serving code before considering a new candidate. If retaining 0.40.22, require a separately authorized matching distribution and fresh comparison. Neither path permits a live request.

The preservation check verified 25 release inventory entries, the candidate and its inputs, both source archives, the V1 claim and result, 17 baseline inputs, 37 review snapshots, nine observations and four dependency manifests. [Checksums](evidence.sha256) cover this handoff and its comparison record.
