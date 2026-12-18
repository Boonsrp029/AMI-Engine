"""Fixed inputs only. Run with Python -I -B -S. No model or server required."""
import json
import socket
import sys
import unittest
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

if __name__ != "__main__":
    raise ImportError("Run this isolated audit as a script")

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import candidate as c

c.setup()


def identity(contract):
    return {"version": "0.40.22", "source_commit": c.SOURCE, "renderer": c.RENDERER,
            "judge": contract["judge_identity"], "parameters": contract["model_parameters"],
            "local_only": True, "thinking_disabled": True, "resident_context": 4096}


def response(case):
    return {"model": "ami-qwen3.5-judge-4k",
            "_debug_info": {"rendered_template": case["expected_frame"]},
            "choices": [{"message": {"role": "", "content": ""}, "finish_reason": None}],
            "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}}


class CandidateChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.expected = c.build()
        from scripts import diagnose_qwen_native_render as render
        cls.render = render
        cls.path = HERE / "candidate.json"
        cls.contract = render.read_json(cls.path.read_bytes())
        c.verify(cls.contract, cls.expected)
        cls.cases = json.loads((c.V8 / "fixtures.json").read_bytes())["cases"]

    def test_offline_boundary(self):
        with self.assertRaisesRegex(RuntimeError, "Offline boundary"):
            socket.socket()

    def test_reconstructed_receipts_and_original_references(self):
        rows = self.contract["offline_receipts"]
        self.assertEqual([(r["fixture"], r["frame_bytes"], r["offline_prompt_tokens"])
                          for r in rows], [("qr-p01", 948, 207), ("qr-p02", 1037, 230)])
        for case, row in zip(self.cases, rows, strict=True):
            self.assertEqual(row["frame_sha256"], case["receipt"]["framed_prompt_sha256"])
            self.assertEqual(row["renderer_reference"], "ollama/v0.40.22/qwen3.5")
            self.assertEqual(case["receipt"]["renderer_reference"], "ollama/v0.40.19/qwen3.5")

    def test_neither_v8_nor_candidate_can_substitute_for_the_other(self):
        with self.assertRaises(ValueError):
            self.render.inspect(self.path, c.sha(c.canonical(self.contract)))
        with self.assertRaises(ValueError):
            c.verify(json.loads((c.V8 / "contract-v8.json").read_bytes()), self.expected)

    def test_changed_contract_rejected_even_when_reencoded(self):
        for key, replacement in [
            ("runtime_version", "0.40.19"), ("runtime_version", "0.40.22+local"),
            ("serving_binary_sha256", "a"*64), ("execution_authorized", True),
            ("native_token_counts_verified", True), ("model_call_budget", False),
            ("server_request_budget", 1), ("authorization_reply", "synthetic"),
            ("offline_receipts", self.contract["offline_receipts"][::-1])]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                c.verify({**self.contract, key: replacement}, self.expected)
        for key in ("source_commit", "renderer_reference", "frame_sha256", "token_ids_sha256"):
            modified = deepcopy(self.contract)
            modified["offline_receipts"][1][key] = "stale"
            with self.subTest(key=key), self.assertRaises(ValueError):
                c.verify(modified, self.expected)

    def test_debug_only_request(self):
        for case, receipt in zip(self.cases, self.contract["offline_receipts"], strict=True):
            request = self.render.render_payload(case["prompt"])
            expected = {"model": "ami-qwen3.5-judge-4k", "temperature": 0.001,
                        "messages": [{"role": "user", "content": case["prompt"]}],
                        "max_tokens": 32, "reasoning_effort": "none", "_debug_render_only": True}
            self.assertEqual(c.canonical(request), c.canonical(expected))
            self.assertEqual(c.sha(c.canonical(request)), receipt["request_sha256"])
            del request["_debug_render_only"]
            self.assertNotEqual(c.sha(c.canonical(request)), receipt["request_sha256"])

    def test_missing_debug_or_unexpected_output(self):
        case = self.cases[1]
        self.assertEqual(self.render.validate_render(response(case), case),
                         self.contract["offline_receipts"][1]["frame_sha256"])
        for change in [
            lambda r: r.pop("_debug_info"),
            lambda r: r["_debug_info"].update(rendered_template=case["expected_frame"] + " "),
            lambda r: r["_debug_info"].update(rendered_template=self.cases[0]["expected_frame"]),
            lambda r: r["choices"][0]["message"].update(content="generated"),
            lambda r: r["choices"][0]["message"].update(reasoning="generated"),
            lambda r: r["choices"][0]["message"].update(tool_calls=[{}]),
            lambda r: r["usage"].update(total_tokens=False),
            lambda r: r["usage"].update(prompt_tokens_details={"cached_tokens": 0}),
            lambda r: r["usage"].update(completion_tokens=1)]:
            record = response(case)
            change(record)
            with self.assertRaises(ValueError):
                self.render.validate_render(record, case)

    def test_synthetic_context_and_identity(self):
        baseline = identity(self.contract)
        c.check_identity(baseline, self.contract)
        for value in (0, 4096):
            c.check_identity(dict(baseline, serving_context_length=value), self.contract)
        for key, bad in [("version", "0.40.19"), ("source_commit", "untrusted"),
                         ("renderer", "ollama/v0.40.19/qwen3.5"), ("thinking_disabled", 1),
                         ("local_only", False), ("resident_context", 0),
                         ("serving_context_length", 8192), ("serving_context_length", False),
                         ("judge", dict(baseline["judge"], digest="0"*64)),
                         ("parameters", dict(baseline["parameters"], num_predict=33))]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                c.check_identity({**baseline, key: bad}, self.contract)

    def test_actual_identity_helper_with_fixed_metadata(self):
        judge = self.render.identity
        meta = {"/api/version": {"version": "0.40.22"},
                "/api/tags": {"models": [{"name": judge.MODEL, "digest": judge.DIGEST}]},
                "/api/show": {"parameters": "\n".join(k+" "+json.dumps(v)
                              for k,v in judge.PARAMETERS.items()), "thinking": {"values": [False]}},
                "/api/ps": {"models": [{"name": judge.MODEL, "digest": judge.DIGEST,
                                         "context_length": 4096}]}}
        with patch.object(judge, "_metadata", side_effect=lambda path, *args: meta[path]) as stub:
            with self.assertRaises(ValueError):
                judge.verify_qwen(runtime_version=self.render.RUNTIME)
            stub.assert_called_once_with("/api/version")
            self.assertEqual(judge.verify_qwen(runtime_version=c.TARGET, require_resident=True)
                             ["runtime_version"], "0.40.22")
            meta["/api/version"]["version"] = "0.40.23"
            with self.assertRaises(ValueError):
                judge.verify_qwen(runtime_version=c.TARGET)

    def test_prompt_total_already_includes_cache(self):
        receipt = self.contract["offline_receipts"][0]
        usage = {"prompt_tokens": 207, "completion_tokens": 2, "total_tokens": 209}
        c.check_count(usage, receipt)
        for cached in (0, 12, 207):
            c.check_count(dict(usage, prompt_tokens_details={"cached_tokens": cached}), receipt)
        for patch_data in [
            {"prompt_tokens": 219, "total_tokens": 221, "prompt_tokens_details": {"cached_tokens": 12}},
            {"prompt_tokens": 195, "total_tokens": 197, "prompt_tokens_details": {"cached_tokens": 12}},
            {"prompt_tokens": True}, {"prompt_tokens": 0}, {"total_tokens": 208},
            {"completion_tokens": 33, "total_tokens": 240},
            {"prompt_tokens_details": {"cached_tokens": 208}},
            {"prompt_tokens_details": {"cached_tokens": False}}]:
            with self.assertRaises(ValueError):
                c.check_count({**usage, **patch_data}, receipt)
        with self.assertRaises(ValueError):
            c.check_count(usage, self.contract["offline_receipts"][1])

    def test_original_deadline_and_claim_binding(self):
        sup = self.render.supervision
        digest = c.sha(c.canonical(self.contract))
        with patch.object(sup.secrets, "token_hex", return_value="f"*64):
            marker, _ = sup.prepare(digest, "qr-p01", 112, 0, clock=lambda: 113, parent_pid=1)
        self.assertEqual(marker["deadline_monotonic"], 190)
        sup.validate_marker(marker, digest, "qr-p01", clock=lambda: 189)
        with self.assertRaises(TimeoutError):
            sup.validate_marker(marker, digest, "qr-p01", clock=lambda: 190)
        with self.assertRaises(ValueError):
            sup.validate_marker(marker, c.OLD_ID, "qr-p01", clock=lambda: 189)

    def test_failed_first_case_and_exclusive_write(self):
        # Existing supervisor only. Use a fake process factory that fails before spawning.
        import tempfile
        with tempfile.TemporaryDirectory(dir=HERE) as tmp:
            out = Path(tmp) / "synthetic"
            contract = {"output_directory": str(out), "contract_sha256": "0"*64}
            with patch.object(self.render, "check_grant"), patch.object(self.render, "inspect"), \
                 patch.object(self.render, "digest", return_value="0"*64), \
                 patch.object(self.render.subprocess, "Popen", side_effect=OSError("fixed launch failure")) as launch:
                result = self.render.supervise(contract, self.cases, "unused", "unused",
                    popen=launch, cleanup=lambda p: True, clock=lambda: 0)
                self.assertFalse(result["passed"])
                self.assertEqual(result["unattempted"], ["qr-p02"])
                launch.assert_called_once()
                with self.assertRaises(FileExistsError):
                    self.render.supervise(contract, self.cases, "unused", "unused",
                        popen=launch, cleanup=lambda p: True, clock=lambda: 0)
                self.assertEqual(launch.call_count, 1)
            claim = out / "qr-p01.claimed.json"
            self.render.write_once(claim, {"owner": 1})
            with self.assertRaises(FileExistsError):
                self.render.write_once(claim, {"owner": 2})
            self.assertEqual(json.loads(claim.read_bytes()), {"owner": 1})


if __name__ == "__main__":
    unittest.main(verbosity=2)
