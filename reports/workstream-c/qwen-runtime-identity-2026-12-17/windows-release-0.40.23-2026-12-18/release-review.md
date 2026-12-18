# AMI 01 · Ollama v0.40.23 Windows AMD64 verification

18 December 2026 · **5 of 5 retained disk hashes match. Runtime admission remains on hold.**

The [retained observation](../installed-comparison-2026-12-18/comparison.json) from 15:07:06–15:07:09 UTC matches the [official release](https://github.com/ollama/ollama/releases/tag/v0.40.23) in all five scoped files. The [comparison](installed-comparison.json) uses the observation's installed fields and repeat reads. Its 0.40.22 reference fields were excluded. No installation was reread. No process, model, listener or Ollama endpoint was inspected.

| File relative to the installation | SHA-256 of both the base ZIP member and saved installation |
| --- | --- |
| ollama.exe | `b91248a9e876752508393051555c231888c8a7929260b513698c7b7560f393c8` |
| lib/ollama/llama-server.exe | `afa7abfd00c3382271c6f91da3a5cc4ba9110f790b374c1ae76b767320aa7bbe` |
| lib/ollama/libllama-server-impl.dll | `5608a1c5600d50920e85c33b229230b9cba9bc31a44853e6bd2b6ec9c21f1a2b` |
| lib/ollama/libllama-common.dll | `b72a3fbc39edf8318ba4d1f9fecedcad50895af16780e767825f0221784e716d` |
| lib/ollama/libllama.dll | `21c60e911fb99f17e79b01f17b71ee6b46696f6884946ddbe7d1d71ed222e012` |

The [expected images](expected-images.json) also agree on size, AMD64 architecture, signed content digest, publisher and timestamp certificates, countersigned time and available embedded build fields. The [earlier 0.40.22 mismatch](../installed-comparison-2026-12-18/comparison.md) and [V1 response](../version-only-v1/result.json) remain valid historical observations. This comparison cannot date an update or identify the runtime that handled v8.

## Source and attribution

The [tag](tag.json) resolves to [commit eaa0a17dfbf61ef062452e45f676c4d8ccc30803](https://github.com/ollama/ollama/commit/eaa0a17dfbf61ef062452e45f676c4d8ccc30803). GitHub reports a valid signature in the [commit record](commit.json). [Static source verification](verify-source.py) reconstructed Git tree `95a1fdddc0521993c585f94462597808b1ea7528` from all 2,014 files and executable modes. It matches both the commit tree and the tree in the signed payload. The [source manifest](source-manifest.json) includes per-file SHA-256 values and the commit-specific download URL. The 27,975,496-byte archive hashes to `d91c61e2797732eda971633009811dc0c4546c785e0634dd0ddd99e4d06bf86c`.

The signed serving binary reports v0.40.23, the same revision, Go 1.26.11, Windows AMD64 and `vcs.modified=false`. The source's [LLAMA_CPP_VERSION](https://github.com/ollama/ollama/blob/eaa0a17dfbf61ef062452e45f676c4d8ccc30803/LLAMA_CPP_VERSION) pins b13269. The [backend comparison](llama-backend-comparison.json) identifies the same revision as the signed common library's `467be7e23` prefix, resolving to `467be7e230bcba3ba9464fd6b3e594b3c6ed1beb`. The previous reference pinned b13085. No backend behavior or compatibility qualification is implied.

## Windows assets and trust limits

The [release record](release.json) identifies release 482269899. The base AMD64 ZIP is asset 893056616 with SHA-256 `c43626a8ce01eb4c7b87cc2feca472871ce4acf040c8a3ddccde176e02af8358`. The base, ROCm and MLX ZIPs and the shared Windows setup executable and script total 5,183,148,086 bytes. All five sizes and hashes match GitHub metadata and all hashes match the [publisher checksum list](sha256sum.txt). That list also matches its GitHub asset digest. The installer and script are stored with an extra .data suffix. Only the installer envelope was checked. ARM64 was outside scope.

The [release run](https://github.com/ollama/ollama/actions/runs/49930124498) matched the exact tag and revision. The [runs](release-runs.json) also include rc4 with the same revision. The [jobs](release-jobs.json) show successful Windows build, packaging and release. Asset upload times fall within the 16 December run. GitHub lists a 14 December publication date preceding the commit and marks the release mutable. Use the retained identifiers and digests for future checks.

The [offline verifier](verify-offline.ps1) hashed 3,633 non-directory ZIP members. All 103 EXE and DLL members were AMD64. Those members, the setup executable and script passed content digest, signature, timestamp countersignature and usage-specific chain checks at signing time. The [verification record](verification.json) identifies Ollama Inc. certificate SHA-256 `ea26e101fc1411d7017d37074fd38ad5c4a815eed58e091edf3c4ae95e0311ce`, also used for the earlier release. Certificate downloads were disabled. Revocation was not checked. All six GitHub attestation lookups returned HTTP 404. The responses are retained. No independent source-to-binary attestation or reproducible build was established.

[Build metadata inspection](inspect-build-metadata.ps1) read bytes directly. The [comparison](compare-retained.py) independently rehashed the five ZIP members and checked the pinned observation. No downloaded code was run or installed. The [inventory](evidence.sha256) covers every file in this directory except itself.

## Handoff

Keep [v8](../../qwen-native-render-repair-2026-12-12/contract-v8.json), the [0.40.22 candidate](../candidate-0.40.22-v1/candidate.json), all source pins and prior evidence unchanged. The prior owner decision covered the 0.40.22 reference. This packet supplies evidence for review of 0.40.23 under [P1 and P2](../candidate-0.40.22-v1/provenance-acceptance.md). It grants no new trust decision or runtime budget.

The next offline decision is whether to pursue a separate 0.40.23 compatibility review and candidate, including changes to serving, runner selection and llama.cpp. Actual process identity, model selection, local confinement, effective runner and compute libraries, and continuity remain unverified under P3–P7. No live action is authorized.
