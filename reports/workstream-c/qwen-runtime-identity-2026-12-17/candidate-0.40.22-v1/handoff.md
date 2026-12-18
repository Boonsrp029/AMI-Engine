# AMI 01 progress and Workstream A handoff

17 December 2026 · **Offline candidate prepared. Live work remains blocked.**

The [source review](../upstream-comparison/compatibility-review.md) supports evaluating Ollama 0.40.22 at source commit `e6d2dbc2842c67bbb5d5c3fa84139e7c226fe694` with upstream llama.cpp tag `b13085`. The [new contract](candidate.json) has a distinct offline schema, no worker or grant entry point, and zero server and model budgets. It pins both the source comparison and the packet code. Serving and runner binary hashes remain null. The [version observation](../version-only-v1/result.json) cannot fill them.

The [v8 failure](../../qwen-native-render-repair-2026-12-12/render-execution-handoff.md) remains consumed with qr-p01 failed, qr-p02 unattempted and zero render POSTs. The V1 grant is also closed. The same fixture names below identify synthetic inputs only. No new attempt or native observation exists.

## Evidence and reproducibility

| Artifact | File SHA-256 |
| --- | --- |
| [Candidate contract](candidate.json) | `82dc132eaccb034ccc54474f6563e119283c5195e407f1ff3cfac25fbbb25963` |
| [Reconstruction](candidate.py) | `2e5513cd115123d22934629eec66ad989d8bc35a4384dc47cab20ec34e9be88c` |
| [Checks](offline_checks.py) | `6285453e00f03a0aed72c960d6bbe1a56a9df49485344e77852d93ecce636bd8` |
| [Second run](offline-results.txt) | `b0585c8f30b515f1f980d13f8ec744b92b76ed448487d5f833bc22b1ebc7909d` |

The builder independently rendered the pinned policy from each synthetic report and context. It used the unchanged AMI framing helper and tokenizer assets to recompute token IDs and their hashes. It did not change the historical callback or substitute new labels in its returned receipts. The candidate renderer reference identifies the reviewed source target. These expectations do not measure the installed runtime.

| Fixture | Frame bytes | Offline tokens | Reserve | Total |
| --- | ---: | ---: | ---: | ---: |
| qr-p01 | 948 | 207 | 32 | 239 |
| qr-p02 | 1,037 | 230 | 32 | 262 |

**11 of 11 checks passed twice.** The second reconstruction was byte-identical. The isolated Python process rejected socket and subprocess audit events. Checks used fixed metadata and synthetic responses, actual pinned render validation and identity helpers, a fake clock, exclusive file creation and a simulated first launch failure. The supervisor test mocked admission and process creation. It cannot establish real process supervision or backend cancellation. The context and cached-count checks specify proposed acceptance behavior outside shared code. No full-suite, live transport, quality or integration claim is made.

The base checkout was `0d74190af44dbdf32b60f6c5c076ca8cb2ead5a8` with prior uncommitted work. The file hashes govern this review. The host's existing bundled Python 3.12.16 read the four pinned package versions from the existing release-check directory. This was an offline interpreter choice, not verification of the 3.12.10 release environment. No package installation, service or environment change was performed.

To reproduce from the repository root in this checkout, use an existing Python 3.12 interpreter with the existing release-check packages. The check entry point reconstructs the candidate and compares it with the saved contract. The builder prints JSON to standard output only. Preserve all files as written.

```powershell
$packet = 'reports/workstream-c/qwen-runtime-identity-2026-12-17/candidate-0.40.22-v1'
$deps = Split-Path (Split-Path (Split-Path (Get-Command node).Source))
$python = Join-Path $deps 'python\python.exe'
& $python -I -B -S "$packet/offline_checks.py"
```

Revalidation matched the v8 canonical contract, 17 input pins, 37 review snapshot files, four dependency manifests, nine observation files and both V1 evidence hashes. All five original upstream references matched. The source manifest and both retained archive hashes were checked. Five-hour usage was 60% at the last check before writing this handoff, below the 85% stop threshold.

## Integration decision for A

The [ownership contract](../../../../docs/concurrency/contract-v1.md#L35) and [Qwen handoff](../../../../docs/concurrency/c-qwen-safety-handoff.md) leave shared runtime integration with A. AMI 01 owns only this packet. A has not approved or integrated it. No other workstream was launched.

1. **A and C review the boundary.** Keep the v8 controller, grant, receipts and evidence directory intact. A decides how a separate exact-version controller, counter reference and qualification binding will be introduced. The existing [controller](../../../../scripts/diagnose_qwen_native_render.py#L49) and [counter](../../../../src/pilot/subtasks/_qwen_prompt_admission.py#L16) remain on 0.40.19. No version range, in-place pin edits, current-schema changes or public API migration are proposed. C can supply version-specific offline expectations from this packet.
2. **Resolve provenance before live admission.** Obtain trusted distribution and executable hashes for the serving and runner builds, with a reviewed way to tie them to the effective local process and backend. Verify local-only routing, exact digest and parameters, absence of extra system/history data, support for disabled thinking and actual resident context 4,096. Reject contradictory serving context. Zero or missing serving context conveys no proof. This work needs separate scope before any host or server inspection.
3. **Revalidate the integrated revision.** A should bind a new contract and fresh output namespace to the chosen implementation, build provenance, source pins and two ordered inputs. Review the [parity loader](../../../../src/pilot/subtasks/_qwen_qualification.py#L39) for exact runtime and complete roster enforcement. Reject mixed builds, duplicate observations, stale identities, missing flags, altered frames and invalid usage. Repeat the affected supervisor, identity, counter and qualification suites offline with the actual integration. Require static review and preserve first-failure, original-deadline and claim controls.
4. **Keep later grants separate.** AMI 02 needs a new explicit bounded render grant covering potential loading and unintended completion before any live access. AMI 03 requires successful frames, a reviewed ordinary-completion protocol and its own grant. Compare measured prompt totals directly without adding cached tokens. Keep raw origins distinct and retain every failure and unattempted case. [Later judge, workflow and quality gates](../../qwen-qualification-chain-2026-12-12/qualification-chain.md) remain open.

Next action is A's review of the proposed interface and missing provenance. This handoff grants no execution, live access, reviewer contact, publication or deployment.
