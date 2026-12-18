"""Compare official ZIP bytes with a pinned observation. No installed paths or live queries."""
import hashlib
import json
from pathlib import Path
import zipfile

here = Path(__file__).resolve().parent
old = here.parent / "installed-comparison-2026-12-18"
def sha(data):
    return hashlib.sha256(data).hexdigest()

def checked(path, digest):
    data = path.read_bytes()
    if sha(data) != digest:
        raise ValueError(path.name)
    return data

def load(name):
    return json.loads((here / name).read_bytes())

observation_sha = "cdc25c53f7567218182f58f0ca27a951a10f9830ce5b459beb5f38a9b43727d8"
checked(old / "evidence.sha256", "af93623ba5dfaccca6df21fa11fbb8f4a701362d131ad62a906bdd5b0ed2b602")
record = json.loads(checked(old / "comparison.json", observation_sha))
verification = load("verification.json")
expected = load("expected-images.json")
package = "ollama-windows-amd64.zip"
asset, = [a for a in verification["assets"] if a["asset"] == package]
if expected["package"] != package or expected["sha256"] != asset["sha256"] or asset["id"] != 893056616:
    raise ValueError("Package binding")
scope = {"ollama.exe", "lib/ollama/llama-server.exe", "lib/ollama/libllama-server-impl.dll",
         "lib/ollama/libllama-common.dll", "lib/ollama/libllama.dll"}
def index(rows):
    if len(rows) != len(scope) or {row["path"] for row in rows} != scope:
        raise ValueError("Unexpected or duplicate image paths")
    return {row["path"]: row for row in rows}

observations = index(record["images"])
images = index(expected["expected_images"])
results = []
with zipfile.ZipFile(here / package) as archive:
    for path in sorted(scope):
        m, = [e for e in asset["members"] if e["path"] == path]
        reference = images[path]
        data = archive.read(path)
        digest = sha(data)
        if not (digest == reference["sha256"] == m["sha256"] == m["image"]["sha256"]
                and len(data) == reference["bytes"] == m["bytes"] and reference["machine"] == "0x8664"):
            raise ValueError(path)
        observed = observations[path]["observed"]
        sig = m["image"]["signature"]
        old_sig = observed["signature"]
        checks = dict(sha256=digest == observed["sha256"] == observed["repeat_sha256"],
                      bytes=len(data) == observed["bytes"], machine=reference["machine"] == observed["machine"],
                      signed_digest=sig["authenticode_sha256"] == old_sig["authenticode_sha256"],
                      publisher=reference["signer_sha256"] == old_sig["signer_sha256"],
                      certificate_pair=sig["chain_key"] == old_sig["signer_sha256"] + "_" + old_sig["tsa_sha256"],
                      timestamp=sig["timestamp_utc"] == old_sig["timestamp_utc"])
        if path == "ollama.exe":
            checks["go_build_info"] = reference["go_build_info"] == observed["go_build_info"]
        if path.endswith("/libllama-common.dll"):
            checks["backend_exports"] = reference["backend_exports"] == observed["backend_exports"]
        results.append(dict(path=path, release_sha256=digest, installed_observation_sha256=observed["sha256"],
                            bytes=len(data), checks=checks))
print(json.dumps(dict(schema="ami01-retained-image-comparison-v1", release=verification["tag"],
    release_id=verification["release_id"], commit=verification["commit"], package=package,
    asset_id=asset["id"], package_sha256=asset["sha256"],
    release_inputs_sha256={name: sha((here / name).read_bytes()) for name in
        ("verification.json", "expected-images.json", "source-manifest.json")},
    observation=old.name + "/comparison.json", observation_sha256=observation_sha,
    attempt_id=record["attempt_id"], observation_start_utc=record["started_utc"],
    observation_end_utc=record["ended_utc"], comparison_field="images[].observed",
    images=results, exact_matches=sum(r["checks"]["sha256"] for r in results),
    all_checks_passed=all(all(r["checks"].values()) for r in results),
    installation_reread=False, runtime_observed=False, runtime_admitted=False), indent=2))
