"""AMI 01 offline candidate. No live entry point, grant or parity report."""
import hashlib
import json
import sys
from importlib.metadata import version
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
V8 = HERE.parent.parent / "qwen-native-render-repair-2026-12-12"
UPSTREAM = HERE.parent / "upstream-comparison"
TARGET = "0.40.22"
RENDERER = "ollama/v0.40.22/qwen3.5"
OLD_ID = "ab41ece477fa083908deff8e96cd69a9f164dbd05b5c90e958e868a905d095e8"
SOURCE = "e6d2dbc2842c67bbb5d5c3fa84139e7c226fe694"
REVIEW = {
    "source-manifest.json": "6a4faa7876ea1a34dda80a34c0fb16f10c8f1129bff00da09267f83eb9dd0912",
    "compatibility-review.md": "9b2142574476fa3b0bf1a240c4b9e1ca2105bb9ee7e3e44625210c4054b6f52a",
    "function-comparison.json": "48e6aa6ca451d91a8fc3970c585684d782e1c9887a30d4013bc7ad7e0d16819b",
}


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
    for name, digest in REVIEW.items():
        checked(UPSTREAM / name, digest)
    source = json.loads((UPSTREAM / "source-manifest.json").read_bytes())
    for row in source["archives"].values():
        checked(UPSTREAM / row["filename"], row["sha256"])
    target = source["archives"][TARGET]
    require(target["commit"] == SOURCE and target["llama_cpp_tag"] == "b13085", "upstream")
    for key, expected in old["package_versions"].items():
        require(version(key) == expected, f"Package mismatch: {key}")
    return old, pins, target


def build():
    old, pins, target = provenance()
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
    for case in cases:
        prompt = template.render(evidence=case["context"], response=case["report"])
        require(prompt == case["prompt"], "policy prompt mismatch")
        frame = admission.render_single_user_no_think(prompt)
        require(frame == case["expected_frame"], "frame mismatch")
        # Recompute token IDs from the verified assets. Never edit or relabel a v8 receipt.
        ids = counter.tokenizer.encode(frame, add_special_tokens=False).ids
        require(0 < len(ids) <= 4064 and len(ids) == case["receipt"]["prompt_tokens"],
                "unexpected offline count")
        receipts.append({
            "fixture": case["id"], "source_id": case["source_id"],
            "prompt_sha256": sha(prompt.encode()), "frame_sha256": sha(frame.encode()),
            "frame_bytes": len(frame.encode()), "offline_prompt_tokens": len(ids),
            "token_ids_sha256": sha(canonical(ids)), "reserved_tokens": 32,
            "context_with_reserve": len(ids) + 32,
            "request_sha256": sha(canonical(render.render_payload(prompt))),
            "renderer_reference": RENDERER, "source_commit": SOURCE,
        })
    return {
        "schema": "ami-01-offline-runtime-candidate-v1", "execution_authorized": False,
        "status": "blocked_pending_build_provenance_and_integration_review",
        "server_request_budget": 0, "model_call_budget": 0, "workflow_activation": False,
        "runtime_version": TARGET, "upstream": target, "review_sha256": REVIEW,
        "serving_binary_sha256": None, "runner_binary_sha256": None,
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


def check_identity(snapshot, contract):
    """Synthetic review interface only. No server or executable discovery."""
    expected = {"version": TARGET, "source_commit": SOURCE, "renderer": RENDERER,
                "judge": contract["judge_identity"], "parameters": contract["model_parameters"],
                "local_only": True, "thinking_disabled": True, "resident_context": 4096}
    reported = snapshot.get("serving_context_length")
    if "serving_context_length" in snapshot:
        require(type(reported) is int and reported in (0, 4096), "serving context")
        expected["serving_context_length"] = reported
    require(canonical(snapshot) == canonical(expected), "synthetic identity mismatch")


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
    require(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
            "Use -I -B -S for the offline check")
    sys.addaudithook(block_external)
    sys.path.extend([str(ROOT), str(ROOT / ".venv-release-check/Lib/site-packages")])


if __name__ == "__main__":
    setup()
    require(len(sys.argv) == 1, "No execution options supported")
    print(json.dumps(build(), ensure_ascii=True, indent=2))
