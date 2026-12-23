# AMI 01 · Ollama 0.40.23 offline candidate

23 December 2026 · **Ready for A/C review. All live budgets remain zero.**

[Candidate JSON](candidate.json) · [Builder](candidate.py) · [Regression checks](offline_checks.py) · [Repeat run](offline-results.txt) · [Checksums](evidence.sha256)

The exact candidate file has SHA-256 `2ae24f03b54535737837cd8027b78c5e06fa8609cfb97b42b54ecf0ee0dad0ef`. This is the first 0.40.23 packet. Its offline schema advances to v2 to keep release expectations, the historical disk sample and unverified runtime state separate. It has no live grant, worker entry point or parity result. It cannot replace an executable v8 contract.

## Frozen expectations

The [source review](../compatibility-0.40.23-2026-12-18/compatibility-review.md) and [release verification](../windows-release-0.40.23-2026-12-18/release-review.md) bind Ollama `eaa0a17dfbf61ef062452e45f676c4d8ccc30803`, llama.cpp b13269 at `467be7e230bcba3ba9464fd6b3e594b3c6ed1beb` and AMD64 asset 893056616. The builder rehashes the base ZIP and its five selected images, then checks the [retained comparison](../windows-release-0.40.23-2026-12-18/installed-comparison.json). The serving and runner fields are expected publisher image hashes. All five matched the 18 December disk observation. No current file, listener or process observation was made.

The builder renders the original policy against each synthetic context and report. It verifies the prompt and frame, computes token IDs from the pinned tokenizer assets without added special tokens, and hashes the IDs and both canonical request shapes. It checks these results against applicable historical controls. The renderer reference describes the candidate target. The shared framing helper still identifies 0.40.19. Neither the upstream renderer nor a model ran.

| Fixture | UTF-8 frame bytes | Offline prompt tokens | Reserve | Total of 4096 |
| --- | ---: | ---: | ---: | ---: |
| qr-p01 | 948 | 207 | 32 | 239 |
| qr-p02 | 1037 | 230 | 32 | 262 |

## Validation and reproduction

All 16 checks passed twice. The repeat build matched the saved JSON byte for byte. The four package versions matched the frozen requirements. The bundled interpreter was Python 3.12.16 with the existing release-check packages. Python 3.12.10 release-environment qualification remains open. The checkout HEAD was `0e79151f72dd92fedadaf82a4d290598bac1fc62`. The file hashes govern the comparison.

From the repository root, using an existing Python 3.12 interpreter in PowerShell, run the following read-only check. It reconstructs and compares the contract in memory and uses temporary synthetic supervisor files inside this packet.

```powershell
$packet = 'reports/workstream-c/qwen-runtime-identity-2026-12-17/candidate-0.40.23-v1'
$node = (Get-Command node -All | Where-Object { $_.Source -like '*CodexPrimaryRuntime*' } | Select-Object -First 1).Source
$python = Join-Path (Split-Path (Split-Path (Split-Path $node))) 'python\python.exe'
& $python -I -B -S "$packet/offline_checks.py"
```

Python audit hooks reject socket and subprocess operations. Tests use the pinned render payload, response validator, fixed identity metadata and a mocked launch failure. The ordinary payload check reads the pinned binding expression as data and substitutes the two prompts without starting NeMo. Checks reject conflicting token limits, mistyped and duplicate fields, unexpected output, tool or history injection, context conflicts, cache double counting, wrong image or version, and malformed terminal sequences. The synthetic event checks cannot establish actual stream handling, process cancellation or live confinement. No full integration suite was run.

Preservation checks covered 17 v8 inputs, 37 review snapshots, nine original observations, four dependency manifests, the two V1 records, both prior source archives, the 0.40.23 archive, and the release and comparison inventories. The [v8 failure](../../qwen-native-render-repair-2026-12-12/render-execution-handoff.md) remains consumed with qr-p01 failed, zero render POSTs and qr-p02 unattempted. The [0.40.22 packet](../candidate-0.40.22-v1/candidate.json) and closed [V1 observation](../version-only-v1/result.json) remain unchanged.

## Remaining decisions

1. **Owner and A** should review the 0.40.23 publisher trust basis, including unchecked revocation and unavailable independent build attestation, and select approved compute libraries. Earlier approval concerned 0.40.22.
2. **A and C** should apply the [provenance checklist](../candidate-0.40.22-v1/provenance-acceptance.md) to this release. Require evidence of actual listener and process identity, effective local model and selected manifest, direct loopback confinement, runner and loaded libraries, and continuity. A must review any shared controller, typed metadata, request validation and parity-loader changes. Revalidate the combined revision with failure, cancellation and evidence-isolation checks before any live proposal.
3. **Separate authorization** is needed for host inspection or any live work. Only a new reviewed grant could cover serialized render attempts, potential loading and unintended completion. Stop on first failure. A subsequent count comparison requires both verified frames and a separate grant. Judge quality and production qualification remain open.
