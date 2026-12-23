"""AMI 01 offline candidate. No live entry point, grant or parity report."""
import hashlib
import json
import sys
from importlib.metadata import version
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
V8 = HERE.parent.parent / "qwen-native-render-repair-2026-12-12"
TARGET = "0.40.23"
RENDERER = "ollama/v0.40.23/qwen3.5"
OLD_ID = "ab41ece477fa083908deff8e96cd69a9f164dbd05b5c90e958e868a905d095e8"
SOURCE = "eaa0a17dfbf61ef062452e45f676c4d8ccc30803"
BACKEND = "467be7e230bcba3ba9464fd6b3e594b3c6ed1beb"
REVIEW = HERE.parent / "compatibility-0.40.23-2026-12-18"
RELEASE = HERE.parent / "windows-release-0.40.23-2026-12-18"
PREVIOUS = HERE.parent / "candidate-0.40.22-v1"
DISK = HERE.parent / "installed-comparison-2026-12-18"
REVIEW_ID = "0d8cb8ce8fcd8737ff6d823088676e536f7b2e6abf3226b964b3025bb902b1aa"
RELEASE_ID = "d8c3b36d942e3b4c31c1088b20d204e0dafd59eb7731bb7963c0a1fe5ff92b9b"
PREVIOUS_ID = "82dc132eaccb034ccc54474f6563e119283c5195e407f1ff3cfac25fbbb25963"
PACKAGE = "ollama-windows-amd64.zip"
SERVING = "ollama.exe"
RUNNER = "lib/ollama/llama-server.exe"
COMMON = "lib/ollama/libllama-common.dll"
PATHS = {SERVING, RUNNER, COMMON, "lib/ollama/libllama-server-impl.dll", "lib/ollama/libllama.dll"}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def checked(path, expected):
    data = path.read_bytes()
    require(sha(data) == expected, f"Changed input: {path.name}")
    return data


def inventory(folder, expected):
    rows = checked(folder / "evidence.sha256", expected).decode().splitlines()
    pairs = [line.split("  ", 1) for line in rows]
    table = {name: digest for digest, name in pairs}
    require(len(table) == len(rows), "Duplicate inventory entry")
    return table


def release_evidence(review):
    """Derive expectations solely from release evidence. Check the historical sample separately."""
    from zipfile import ZipFile
    hashes = inventory(RELEASE, RELEASE_ID)

    def record(name):
        return json.loads(checked(RELEASE / name, hashes[name]))

    source = record("source-manifest.json")
    target = review["archives"][TARGET]
    require(all(source[k] == v for k, v in target.items()) and source["commit"] == SOURCE
            and source["llama_cpp_tag"] == "b13269" and source["tree_reconstructed"] is True,
            "Release source reference")
    verification = record("verification.json")
    base, = [a for a in verification["assets"] if a["asset"] == PACKAGE]
    expected = record("expected-images.json")
    require(verification["commit"] == SOURCE and verification["tag"] == "v" + TARGET
            and verification["release_id"] == 482269899 and base["id"] == 893056616
            and base["api_digest_match"] is True and base["checksum_match"] is True
            and expected["package"] == PACKAGE
            and expected["sha256"] == base["sha256"] == hashes[PACKAGE], "Release binding")
    images = {item["path"]: item for item in expected["expected_images"]}
    require(images.keys() == PATHS and len(expected["expected_images"]) == 5, "Image roster")
    require(images[SERVING]["go_build_info"]["vcs.revision"] == SOURCE
            and images[SERVING]["go_build_info"]["version"] == "v" + TARGET
            and images[COMMON]["backend_source_commit"] == BACKEND
            and images[COMMON]["backend_source_tag"] == "b13269", "Embedded build identity")
    signer = "ea26e101fc1411d7017d37074fd38ad5c4a815eed58e091edf3c4ae95e0311ce"
    with (RELEASE / PACKAGE).open("rb") as raw:
        require(hashlib.file_digest(raw, "sha256").hexdigest() == base["sha256"], "Package bytes")
        with ZipFile(raw) as archive:
            for path, item in images.items():
                member, = [m for m in base["members"] if m["path"] == path]
                sig = member["image"]["signature"]
                require(item["machine"] == "0x8664" and item["signer_sha256"] == signer
                        and sig["chain_key"].split("_")[0] == signer
                        and all(sig[k] is True for k in ("digest_match", "cms_and_countersignature_verified",
                                                        "chains_valid_at_timestamp_no_revocation"))
                        and archive.getinfo(path).file_size == item["bytes"]
                        and sha(archive.read(path)) == member["sha256"] == item["sha256"], path)
    pins = {path: item["sha256"] for path, item in images.items()}
    comparison = record("installed-comparison.json")
    disk = json.loads(checked(DISK / "comparison.json", comparison["observation_sha256"]))
    observed = {item["path"]: item["observed"] for item in disk["images"]}
    require(comparison["commit"] == SOURCE and comparison["all_checks_passed"] is True
            and comparison["package_sha256"] == base["sha256"]
            and comparison["attempt_id"] == disk["attempt_id"]
            and observed.keys() == PATHS and review["installed_hashes_rechecked_from_records"] == pins
            and all(observed[p]["sha256"] == observed[p]["repeat_sha256"] == pins[p] for p in PATHS),
            "Historical image comparison")
    return {
        "release_id": verification["release_id"], "asset_id": base["id"], "package": PACKAGE,
        "package_sha256": base["sha256"], "architecture": "windows/amd64",
        "publisher_certificate_sha256": signer, "backend_commit": BACKEND,
        "expected_images_sha256": pins, "inventory_sha256": RELEASE_ID,
        "verification_sha256": hashes["verification.json"],
        "trust_decision": "pending_for_0.40.23", "compute_library_selection": None,
    }, {
        "attempt_id": disk["attempt_id"], "observation_sha256": comparison["observation_sha256"],
        "comparison_sha256": hashes["installed-comparison.json"], "matching_images": 5,
        "runtime_observed": False,
    }


def check_history():
    snapshot = json.loads(checked(V8 / "review-manifest-v8.json",
        "11b8c05077edb817501180c4385e863b66b059d2956ee13059b19ed7d0a4ff1f"))
    for row in snapshot["files"].values():
        checked(V8 / row["snapshot_file"], row["sha256"])
    preservation = json.loads(checked(V8 / "preservation-v8.json",
        "7574cab55be226568279a7a06e110a863264d2664fd8a2404d884aecaed7e93c"))
    for name, digest in preservation["dependency_manifests_unchanged"].items():
        checked(ROOT / name, digest)
    checked(V8 / "render-grant.json", "be2967fbb55b10b9daf2083372da915cd0877b1ba7cc1ccea064f6f45164a8f3")
    directory = V8 / "native-observations-v1"
    roster = sorted((p.name, sha(p.read_bytes())) for p in directory.iterdir())
    require(sha(canonical(roster)) == "1bd6859d2166fe5dc9f862817f948eab70080f6e3fa0cb5ebbbd5ad9501baa02",
            "Consumed render observations")
    v1 = HERE.parent / "version-only-v1"
    checked(v1 / "claim.json", "7a3a582b8d7eb8fc73f7f865de21f99589772366f377ee9296e57a0e70b8a981")
    checked(v1 / "result.json", "169b211fd9c8fb905e923885dd249a8fb321c45cc77eeaafedebb137174a9698")


def provenance():
    old = json.loads(checked(V8 / "contract-v8.json",
        "2431a25fb45088347a72935c90441222cb50ba3a8b6c54229690dfdc85c5586a"))
    require(old.pop("contract_sha256") == OLD_ID == sha(canonical(old)), "v8 identity")
    # Interpret retained Windows paths relative to the original project root.
    from pathlib import PureWindowsPath
    pins = {}
    for name, digest in old["input_sha256"].items():
        rel = PureWindowsPath(name).relative_to(old["project_root"]).as_posix()
        checked(ROOT / rel, digest)
        pins[rel] = digest
    require(len(pins) == 17, "v8 roster")
    check_history()
    prior = json.loads(checked(PREVIOUS / "candidate.json", PREVIOUS_ID))
    require(prior["baseline"]["input_sha256"] == pins and prior["runtime_version"] == "0.40.22",
            "Historical candidate")
    for name, digest in prior["packet_sha256"].items():
        checked(PREVIOUS / name, digest)
    review_hashes = inventory(REVIEW, REVIEW_ID)
    records = {name: checked(REVIEW / name, digest) for name, digest in review_hashes.items()}
    review = json.loads(records["comparison.json"])
    for name, digest in review["inputs_sha256"].items():
        checked(ROOT / name, digest)
    release, history = release_evidence(review)
    for key, expected in old["package_versions"].items():
        require(version(key) == expected, f"Package mismatch: {key}")
    return old, pins, prior, review, review_hashes, release, history


def build():
    old, pins, prior, review, review_hashes, release, history = provenance()
    from jinja2.sandbox import SandboxedEnvironment
    from src.pilot.subtasks import _qwen_prompt_admission as admission
    from scripts import diagnose_qwen_native_render as render

    require(render.RUNTIME == old["runtime_version"] == "0.40.19", "v8 pin drift")
    require(admission.RENDERER_REFERENCE == "ollama/v0.40.19/qwen3.5", "counter drift")
    require(canonical(render.identity.SNAPSHOT) == canonical(old["judge_identity"])
            and canonical(render.identity.PARAMETERS) == canonical(old["model_parameters"]),
            "judge identity")
    policy = "src/pilot/subtasks/_qwen_source_support.txt"
    template = SandboxedEnvironment().from_string(checked(ROOT / policy, pins[policy]).decode())
    assets = HERE.parent.parent / "qwen-safety-repair-2026-12-03" / "counter-assets.json"
    counter = admission.QwenPromptAdmission(assets, asset_sha256=old["asset_sha256"],
                                            metadata_sha256=old["metadata_sha256"])
    fixture = V8 / "fixtures.json"
    fixture_sha = pins[fixture.relative_to(ROOT).as_posix()]
    cases = json.loads(checked(fixture, fixture_sha))["cases"]
    require([c["id"] for c in cases] == ["qr-p01", "qr-p02"], "fixture order")
    receipts = []
    for case, past, control in zip(cases, prior["offline_receipts"], review["fixture_reconstruction"], strict=True):
        prompt = template.render(evidence=case["context"], response=case["report"])
        require(prompt == case["prompt"], "policy prompt mismatch")
        frame = admission.render_single_user_no_think(prompt)
        require(frame == case["expected_frame"], "frame mismatch")
        # Recompute token IDs from the verified assets. Never edit or relabel a v8 receipt.
        ids = counter.tokenizer.encode(frame, add_special_tokens=False).ids
        require(0 < len(ids) <= 4064 and len(ids) == case["receipt"]["prompt_tokens"],
                "unexpected offline count")
        request = render.render_payload(prompt)
        ordinary = {k: v for k, v in request.items() if k != "_debug_render_only"}
        check_request(canonical(request), prompt, debug=True)
        check_request(canonical(ordinary), prompt, debug=False)
        receipt = {
            "fixture": case["id"], "source_id": case["source_id"],
            "prompt_sha256": sha(prompt.encode()), "frame_sha256": sha(frame.encode()),
            "frame_bytes": len(frame.encode()), "offline_prompt_tokens": len(ids),
            "token_ids_sha256": sha(canonical(ids)), "reserved_tokens": 32,
            "context_with_reserve": len(ids) + 32,
            "request_sha256": sha(canonical(request)),
            "ordinary_payload_canonical_sha256": sha(canonical(ordinary)),
            "renderer_reference": RENDERER, "source_commit": SOURCE,
        }
        for key in ("fixture", "source_id", "prompt_sha256", "frame_sha256", "frame_bytes",
                    "offline_prompt_tokens", "token_ids_sha256", "request_sha256"):
            require(receipt[key] == past[key], "Reconstructed value differs: " + key)
        require(all(receipt[k] == control[k] for k in ("fixture", "frame_sha256", "request_sha256")),
                "Source review control differs")
        receipts.append(receipt)
    return {
        "schema": "ami-01-offline-runtime-candidate-v2", "execution_authorized": False,
        "status": "offline_only_pending_trust_runtime_binding_and_integration",
        "server_request_budget": 0, "model_call_budget": 0, "workflow_activation": False,
        "runtime_version": TARGET, "upstream": review["archives"][TARGET],
        "review_inventory_sha256": REVIEW_ID, "review_sha256": review_hashes,
        "previous_candidate_sha256": PREVIOUS_ID, "release_reference": release,
        "historical_disk_comparison": history,
        "serving_binary_sha256": release["expected_images_sha256"][SERVING],
        "runner_binary_sha256": release["expected_images_sha256"][RUNNER],
        "effective_process_identity_verified": False, "effective_model_verified": False,
        "continuity_verified": False, "runtime_admitted": False, "live_grant": None,
        "render_post_budget": 0, "generation_budget": 0, "retries": 0, "warmups": 0,
        "case_ids": [row["fixture"] for row in receipts],
        "request_constraints": {"max_tokens": 32, "max_completion_tokens": "forbidden",
                                "reasoning_effort": "none", "single_user_text_only": True,
                                "debug_flag_required_for_render": True, "stream_field": "forbidden"},
        "local_routing_verified": False, "native_rendering_verified": False,
        "native_token_counts_verified": False, "qualification_complete": False,
        "baseline": {"contract_sha256": OLD_ID, "grant_closed": True,
                     "failed": ["qr-p01"], "unattempted": ["qr-p02"],
                     "input_sha256": pins},
        "judge_identity": old["judge_identity"], "model_parameters": old["model_parameters"],
        "policy_sha256": pins[policy], "package_versions": old["package_versions"],
        "tokenizer_asset_sha256": old["asset_sha256"], "metadata_sha256": old["metadata_sha256"],
        "counter_version": admission.VERSION, "renderer_reference": RENDERER,
        "fixture_sha256": fixture_sha, "offline_receipts": receipts,
        "packet_sha256": {name: sha((HERE / name).read_bytes())
                          for name in ("candidate.py", "offline_checks.py")},
    }


def verify(candidate, expected):
    require(canonical(candidate) == canonical(expected), "Candidate differs from reconstruction")


def check_request(raw, prompt, *, debug):
    """Fixed wire examples. Compare typed values while allowing JSON escaping differences."""
    from scripts.diagnose_qwen_native_render import read_json
    require(type(debug) is bool and type(prompt) is str and prompt, "Request kind")
    expected = {"model": "ami-qwen3.5-judge-4k", "temperature": 0.001,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 32, "reasoning_effort": "none"}
    if debug:
        expected["_debug_render_only"] = True
    require(canonical(read_json(raw)) == canonical(expected), "Unreviewed request")


def check_debug(raw, case):
    from scripts.diagnose_qwen_native_render import read_json, validate_render
    value = read_json(raw)
    require(type(value) is dict and "error" not in value, "Error envelope")
    result = validate_render(value, case)
    choice = value["choices"][0]
    require(all("error" not in part for part in (value["_debug_info"], choice, choice["message"])),
            "Contradictory nested error")
    return result


def check_identity(snapshot, contract):
    """Strict synthetic evidence shape only. Cannot prove live routing or process selection."""
    require(type(snapshot) is dict, "Snapshot expected")
    expected = {"version": TARGET, "source_commit": SOURCE, "renderer": RENDERER,
                "judge": contract["judge_identity"], "parameters": contract["model_parameters"],
                "images": contract["release_reference"]["expected_images_sha256"],
                "local_only": True, "thinking_disabled": True, "resident_context": 4096,
                "format": "gguf", "family": "qwen35", "parser": "qwen3.5",
                "system": "", "history": [], "remote_host": "", "remote_model": ""}
    if "serving_context_length" in snapshot:
        reported = snapshot["serving_context_length"]
        require(type(reported) is int and reported in (0, 4096), "Serving context")
        expected["serving_context_length"] = reported
    require(canonical(snapshot) == canonical(expected), "Synthetic identity mismatch")


def check_show(show, contract):
    from scripts.diagnose_qwen_native_render import read_json
    require(type(show) is dict and type(show.get("parameters")) is str, "Missing parameters")
    params = {}
    for line in show["parameters"].splitlines():
        name, raw = line.split(None, 1)
        require(name not in params, "Duplicate parameter")
        params[name] = read_json(raw)
    require(canonical(params) == canonical(contract["model_parameters"]), "Typed parameter mismatch")
    thinking = show.get("thinking")
    require(type(thinking) is dict and type(thinking.get("values")) is list
            and any(v is False for v in thinking["values"]), "No literal false support")
    require(all(show.get(key, "") == "" for key in ("remote_host", "remote_model", "system"))
            and show.get("messages", []) == [], "Remote target or injected history")
    context = show.get("serving_context_length", 0)
    require(type(context) is int and context in (0, 4096), "Serving context")


def check_sequence(rows, contract):
    """Synthetic terminal-state regression only. No parity evidence is created."""
    receipts = contract["offline_receipts"]
    require(type(rows) is list and len(rows) == len(receipts) == 2, "Incomplete roster")
    seen = set()
    for row, receipt in zip(rows, receipts, strict=True):
        require(type(row) is dict and set(row) == {"fixture", "attempt", "version", "package_sha256",
                "request_sha256", "events", "usage", "deadline", "finished"}, "Unexpected result")
        attempt = row["attempt"]
        require(type(attempt) is str and attempt.strip() and attempt not in seen, "Duplicate attempt")
        seen.add(attempt)
        require(row["fixture"] == receipt["fixture"] and row["version"] == TARGET
                and row["package_sha256"] == contract["release_reference"]["package_sha256"]
                and row["request_sha256"] == receipt["ordinary_payload_canonical_sha256"], "Binding")
        require(type(row["finished"]) is int and type(row["deadline"]) is int
                and 0 <= row["finished"] < row["deadline"], "Late result")
        events = row["events"]
        require(type(events) is list and events and events[-1] == "final"
                and all(e == "partial" for e in events[:-1]), "Missing or failed terminal event")
        check_count(row["usage"], receipt)


def check_count(usage, receipt):
    """Compare a fixed ordinary completion example. No runtime proof is emitted."""
    keys = {"prompt_tokens", "completion_tokens", "total_tokens"}
    require(isinstance(usage, dict) and set(usage) in (keys, keys | {"prompt_tokens_details"}),
            "usage schema")
    require(all(type(usage[k]) is int for k in keys), "integer counters")
    n, generated = usage["prompt_tokens"], usage["completion_tokens"]
    require(n == receipt["offline_prompt_tokens"] and 0 < n <= 4064
            and 0 <= generated <= 32 and usage["total_tokens"] == n + generated, "usage totals")
    if "prompt_tokens_details" in usage:
        detail = usage["prompt_tokens_details"]
        require(isinstance(detail, dict) and set(detail) == {"cached_tokens"}, "cache schema")
        cached = detail["cached_tokens"]
        require(type(cached) is int and 0 <= cached <= n, "cache is a subset of prompt tokens")


def block_external(event, args):
    if event.startswith(("socket.", "subprocess.")) or event in ("os.system", "os.startfile"):
        raise RuntimeError(f"Offline boundary: {event}")


def setup():
    require(sys.version_info[:2] == (3, 12), "Use existing Python 3.12")
    require(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
            "Use -I -B -S for the offline check")
    sys.addaudithook(block_external)
    sys.path.extend([str(ROOT), str(ROOT / ".venv-release-check/Lib/site-packages")])


if __name__ == "__main__":
    setup()
    require(len(sys.argv) == 1, "No execution options supported")
    print(json.dumps(build(), ensure_ascii=True, indent=2))
