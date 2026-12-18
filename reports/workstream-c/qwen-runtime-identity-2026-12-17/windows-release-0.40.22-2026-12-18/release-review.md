# AMI 01 · Ollama v0.40.22 Windows release verification

18 December 2026 · Offline artifact evidence · **No runtime admission**

**All six official Windows assets matched both the GitHub asset digests and the publisher's SHA-256 list.** All 130 EXE and DLL members across the four ZIPs, the installer and the PowerShell script passed content digest, signature, timestamp countersignature and offline certificate-chain checks. Certificate revocation was not checked. No downloaded file was run, installed, imported as code or used to contact Ollama.

Use the [expected image hashes](expected-images.json) for a future comparison, subject to owner approval of the trust basis. The [full evidence](verification.json) contains the file hashes, member paths, signature results and certificate identities. The [inventory](evidence.sha256) covers the retained files except itself. All records are separate from the [offline candidate](../candidate-0.40.22-v1/candidate.json). Its serving and runner hashes remain null.

## Acquisition and integrity

The [official release](https://github.com/ollama/ollama/releases/tag/v0.40.22) has ID 469980850. The [release record](release.json) gives each asset ID, browser download URL, byte length, uploader, upload times and digest. The [published checksum list](sha256sum.txt) itself matched GitHub's SHA-256 `713fa2b0f5534b87a617839cc74f15a3a59cf6834225a03a761e55165095a0d6`. The list and API share a publisher and distribution channel. Neither was treated as an independently signed build statement.

| Exact published name | Bytes | SHA-256 |
| --- | ---: | --- |
| ollama-windows-amd64.zip | 1,770,695,005 | `8c07d3b7cdc20d8d5a5e129b44f2001e1bd55a06623c448ddcfa91673103f0a8` |
| ollama-windows-arm64.zip | 463,763,163 | `5365065ba4c90299453726ad209fbe018afca1f135e120ba0b2a3461e11797b7` |
| ollama-windows-amd64-rocm.zip | 282,148,504 | `6c605f1e61416c4e6dc105926459708962980bdead5a7d0fb09779f5bfce64dd` |
| ollama-windows-amd64-mlx.zip | 927,071,906 | `cdfd0c21e0d833d578f8ddc744ed1cc3191bff29cdc9cbbec24d29577e391a76` |
| OllamaSetup.exe | 2,044,830,112 | `540e14f8a23d49aa0af3fdcd558e920834482b0c8dfcb8d61ae6356a923dd988` |
| install.ps1 | 23,242 | `95ad2c292dfdf29cecb4133a9a8366ca4d7a8d6522dbc6a2c5f895afe9b8dc9d` |

Total release payload is 5,488,531,932 bytes. Both architectures and the two AMD64 add-ons were retained because no installed platform or backend was assumed. The installer and install script have an extra `.data` filename suffix locally. Their bytes are unchanged. The installer was checked as a signed outer file only. ZIP membership is no proof of what an installer put on a host.

## Provenance findings

1. The [tag](tag.json) points to [commit e6d2dbc2842c67bbb5d5c3fa84139e7c226fe694](https://github.com/ollama/ollama/commit/e6d2dbc2842c67bbb5d5c3fa84139e7c226fe694). GitHub's [commit record](commit.json) reports a valid signature. The [release run](https://github.com/ollama/ollama/actions/runs/48716800581) was selected by exact tag and commit, excluding the release candidate in the [run list](release-runs.json). The [job record](release-jobs.json) records successful Windows packaging, checksum generation and publishing. Asset uploads on 11 December fall within this run. The release API's publication date is 5 December, earlier than the commit. It reports `immutable=false`. Use the retained asset IDs and hashes rather than relying on date or tag alone.
2. Both signed ZIP copies of `ollama.exe` contain Go module `github.com/ollama/ollama`, version `v0.40.22`, the full reviewed commit, `vcs.modified=false`, Go 1.26.11 and the respective Windows architecture. Both signed `libllama-common.dll` files expose the static commit value `aa16847d7`. GitHub's [backend comparison](llama-backend-comparison.json) resolves that prefix to the same commit as [llama.cpp b13085](https://github.com/ggml-org/llama.cpp/commit/aa16847d7c49c1094d076dc8e1cdd2413b485a98), matching the [source review](../upstream-comparison/compatibility-review.md). This is signed embedded metadata. It does not independently reproduce the build or prove the inputs of every library.
3. All seven public GitHub attestation queries, covering the six artifacts and checksum list, returned HTTP 404. Exact requests are in the verification JSON and responses are retained as `attestations-<published-name>.json`. No independently verifiable source-to-binary attestation was obtained. These responses do not prove that none exists.
4. The signer certificate identifies **Ollama Inc.** with SHA-256 `ea26e101fc1411d7017d37074fd38ad5c4a815eed58e091edf3c4ae95e0311ce`. Offline chains reached DigiCert CS ECC P384 Root G5 and DigiCert Assured ID Root CA for code signing and time stamping respectively. The countersigned times span 2026-12-11 05:17:19–05:19:59 UTC. These checks used the available system trust roots at the countersigned times with certificate downloads disabled. No online or cached revocation decision is claimed.
5. **ARM64 exception for review.** The ARM64 ZIP's `lib/ollama/cuda_v13/vcruntime140_1.dll` has PE machine field `0x8664`. It passed signature checks. The serving executable, runner and three key libraries in that ZIP all have `0xAA64`. Review the mixed field before accepting ARM64 CUDA. Static header values alone do not establish a load failure.

## Serving and runner reference values

These are full-file SHA-256 digests of signed ZIP members. Use the paired architecture and the exact backend library inventory. The runner executable is only 23,944 bytes in each base ZIP. The separate implementation DLL is important to the comparison.

| Image | AMD64 | ARM64 |
| --- | --- | --- |
| ollama.exe | `617acbf666264a4cce56b068280261f3e21eda9cc8983dee124c3a2791c6d00f` | `3537509c494ecfb4923631a9f8e803d8f20863d10148db5d7db3d911882fa23d` |
| lib/ollama/llama-server.exe | `9b6a73dde64ac8be2d125f7cf21c3cb87aa571a403c684455ac6dd5f69002014` | `fb2653bc2e5eda884f0d0d1c2fde7d9f7f4b98941d2c291191ee36d49f83f1f8` |
| lib/ollama/libllama-server-impl.dll | `433e74091f4d996d989d30e141b5809b3bb69df0dbd9fcfadf6519f882e93577` | `06f04cce334fd5bf18dcf6f99f7eee61a1174ce63e6a540c0eb1bef0967fbb8f` |

## Scope and handoff

The [offline verifier](verify-offline.ps1) used PowerShell 7.7.0 and .NET 11.0.0 to hash 3,664 non-directory members in memory or by streaming. It checked the PE digest against the signed content, script digest against its signature block, CMS signatures, countersignatures and usage-specific chains. This was a focused static check, not a Windows installation or application-control decision. [Build metadata inspection](inspect-build-metadata.ps1) read bytes and PE export data without loading the binaries. The two local review scripts are separate from the downloaded install script.

For [P1–P2](../candidate-0.40.22-v1/provenance-acceptance.md), the packet now supplies release records, signed publisher identities and expected image hashes. The owner still needs to decide whether publisher signatures, offline trust chains and corroborating build metadata suffice given the absent attestation and revocation status. Keep P3–P7 open. The machine's installed distribution, effective process images, model identity, confinement and continuity were deliberately outside scope. A separate grant is needed for any such inspection. No new server, rendering or inference allowance exists.
