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
    return {"version": "0.40.23", "source_commit": c.SOURCE, "renderer": c.RENDERER,
            "judge": contract["judge_identity"], "parameters": contract["model_parameters"],
            "local_only": True, "thinking_disabled": True, "resident_context": 4096,
            "images": deepcopy(contract["release_reference"]["expected_images_sha256"]),
            "format": "gguf", "family": "qwen35", "parser": "qwen3.5",
            "system": "", "history": [], "remote_host": "", "remote_model": ""}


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
        cls.asserted_bytes = (json.dumps(cls.expected, ensure_ascii=True, indent=2) + "\n").encode()
        c.require(cls.path.read_bytes() == cls.asserted_bytes, "Saved bytes differ")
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
            self.assertEqual(row["renderer_reference"], "ollama/v0.40.23/qwen3.5")
            self.assertEqual(case["receipt"]["renderer_reference"], "ollama/v0.40.19/qwen3.5")

    def test_neither_v8_nor_candidate_can_substitute_for_the_other(self):
        with self.assertRaises(ValueError):
            self.render.inspect(self.path, c.sha(c.canonical(self.contract)))
        with self.assertRaises(ValueError):
            c.verify(json.loads((c.V8 / "contract-v8.json").read_bytes()), self.expected)

        with self.assertRaises(ValueError):
            c.verify(json.loads((c.PREVIOUS / "candidate.json").read_bytes()), self.expected)

    def test_changed_contract_rejected_even_when_reencoded(self):
        for key, replacement in [
            ("runtime_version", "0.40.19"), ("runtime_version", "0.40.22"), ("runtime_version", "0.40.23+local"),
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
        for key, bad in [("version", "0.40.19"), ("version", "0.40.22"),
                         ("images", {**baseline["images"], c.RUNNER: "0"*64}), ("history", [{}]),
                         ("remote_host", "remote"), ("parser", "other"), ("source_commit", "untrusted"),
                         ("renderer", "ollama/v0.40.19/qwen3.5"), ("thinking_disabled", 1),
                         ("local_only", False), ("resident_context", 0),
                         ("serving_context_length", 8192), ("serving_context_length", False),
                         ("judge", dict(baseline["judge"], digest="0"*64)),
                         ("parameters", dict(baseline["parameters"], num_predict=33))]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                c.check_identity({**baseline, key: bad}, self.contract)

    def test_actual_identity_helper_with_fixed_metadata(self):
        judge = self.render.identity
        meta = {"/api/version": {"version": "0.40.23"},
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
                             ["runtime_version"], "0.40.23")
            meta["/api/version"]["version"] = "0.40.22"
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

    def test_release_and_authority_boundary(self):
        contract = self.contract
        self.assertEqual(contract["runtime_version"], "0.40.23")
        self.assertEqual(contract["release_reference"]["expected_images_sha256"].keys(), c.PATHS)
        self.assertEqual(contract["serving_binary_sha256"],
                         "b91248a9e876752508393051555c231888c8a7929260b513698c7b7560f393c8")
        self.assertEqual(contract["runner_binary_sha256"],
                         "afa7abfd00c3382271c6f91da3a5cc4ba9110f790b374c1ae76b767320aa7bbe")
        self.assertEqual(contract["upstream"]["llama_cpp_tag"], "b13269")
        for key in ("execution_authorized", "workflow_activation", "qualification_complete",
                    "runtime_admitted", "local_routing_verified", "native_rendering_verified",
                    "effective_process_identity_verified", "native_token_counts_verified"):
            self.assertIs(contract[key], False)
        for key in ("server_request_budget", "model_call_budget", "generation_budget",
                    "render_post_budget", "retries", "warmups"):
            self.assertEqual(c.canonical(contract[key]), b"0")
        self.assertIsNone(contract["live_grant"])
        for key in ("package_sha256", "backend_commit", "trust_decision", "publisher_certificate_sha256"):
            broken = deepcopy(contract)
            broken["release_reference"][key] = "other"
            with self.subTest(key=key), self.assertRaises(ValueError):
                c.verify(broken, self.expected)
        for path in c.PATHS:
            broken = deepcopy(contract)
            broken["release_reference"]["expected_images_sha256"][path] = "0"*64
            with self.subTest(path=path), self.assertRaises(ValueError):
                c.verify(broken, self.expected)

    def test_both_payload_shapes_and_limit_precedence(self):
        # Read just the pinned ordinary payload literal. No NeMo imports, clients or framework startup.
        import ast
        source = c.ROOT / "src/pilot/subtasks/_qwen_safety.py"
        tree = ast.parse(c.checked(source, self.contract["baseline"]["input_sha256"][
            source.relative_to(c.ROOT).as_posix()]))
        owner, = [v for v in tree.body if isinstance(v, ast.ClassDef) and v.name == "_LocalJudgeFramework"]
        bind, = [v for v in owner.body if isinstance(v, ast.FunctionDef) and v.name == "bind_request"]
        dump, = [v for v in ast.walk(bind) if isinstance(v, ast.Call) and ast.unparse(v.func) == "json.dumps"]
        for case, receipt in zip(self.cases, self.contract["offline_receipts"], strict=True):
            prompt = case["prompt"]
            names = {"MODEL": self.render.identity.MODEL, "prompt": prompt}

            class Substitute(ast.NodeTransformer):
                def visit_Name(self, node):
                    return ast.Constant(names[node.id])

            ordinary = ast.literal_eval(Substitute().visit(deepcopy(dump.args[0])))
            wire = json.dumps(ordinary, **{arg.arg: ast.literal_eval(arg.value) for arg in dump.keywords})
            c.check_request(wire.encode(), prompt, debug=False)
            self.assertEqual(c.sha(c.canonical(ordinary)), receipt["ordinary_payload_canonical_sha256"])
            for debug in (False, True):
                payload = self.render.render_payload(prompt) if debug else ordinary
                raw = c.canonical(payload)
                c.check_request(raw, prompt, debug=debug)
                with self.assertRaises(ValueError):
                    c.check_request(raw, prompt, debug=not debug)
                for field in (b'"max_tokens":32,', b'"reasoning_effort":"none",'):
                    with self.assertRaises(ValueError):
                        c.check_request(b"{" + field + raw[1:], prompt, debug=debug)
                bad = [{"max_completion_tokens": v} for v in (None, 0, -1, 1, 32, 64)]
                bad += [{"max_tokens": v} for v in (True, 32.0, 33, "32", None)]
                bad += [{"tools": []}, {"_debug_render_only": 1}, {"stream": False},
                        {"messages": [{"role": "system", "content": "prefix"}] + ordinary["messages"]},
                        {"reasoning_effort": "low"}, {"model": "another"}]
                for change in bad:
                    with self.subTest(change=change, debug=debug), self.assertRaises(ValueError):
                        c.check_request(c.canonical({**payload, **change}), prompt, debug=debug)

    def test_typed_show_and_remote_rejection(self):
        lines = "\n".join(k+" "+json.dumps(v) for k,v in self.contract["model_parameters"].items())
        show = {"parameters": lines, "thinking": {"values": [True, False]}}
        c.check_show(show, self.contract)
        for n in (0, 4096):
            c.check_show(dict(show, serving_context_length=n), self.contract)
        for change in ({"parameters": lines + "\nnum_ctx 4096"},
                       {"parameters": lines.replace("num_ctx 4096", "num_ctx 4096.0")},
                       {"thinking": {"values": [0]}}, {"thinking": {"values": [True]}},
                       {"serving_context_length": False}, {"serving_context_length": 2048},
                       {"system": "injected"}, {"messages": [{}]}, {"remote_host": "remote"},
                       {"remote_model": "remote"}, {"remote_host": "remote", "remote_model": "other"}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                c.check_show({**show, **change}, self.contract)

    def test_error_cannot_coexist_with_debug_success(self):
        case = self.cases[0]
        good = response(case)
        c.check_debug(c.canonical(good), case)
        for obj in (good, good["choices"][0], good["choices"][0]["message"], good["_debug_info"]):
            obj["error"] = "synthetic"
            with self.assertRaises(ValueError):
                c.check_debug(c.canonical(good), case)
            del obj["error"]
        with self.assertRaises(ValueError):
            c.check_debug(b'{"usage":{},' + c.canonical(good)[1:], case)

    def test_stage_terminal_and_attempt_binding(self):
        rows = []
        for r in self.contract["offline_receipts"]:
            n = r["offline_prompt_tokens"]
            rows.append(dict(fixture=r["fixture"], attempt="synthetic-"+r["fixture"], version=c.TARGET,
                             package_sha256=self.contract["release_reference"]["package_sha256"],
                             request_sha256=r["ordinary_payload_canonical_sha256"],
                             events=["partial", "final"], finished=89, deadline=90,
                             usage=dict(prompt_tokens=n, completion_tokens=1, total_tokens=n+1)))
        c.check_sequence(rows, self.contract)
        for roster in ([], rows[:1], rows[::-1], rows + rows, [rows[0], rows[0]]):
            with self.assertRaises(ValueError):
                c.check_sequence(roster, self.contract)
        for events in ([], ["partial"], ["partial", "error"], ["partial", "eof"], ["cancel", "final"],
                       ["final", "error"], ["final", "final"], ["timeout"], ["partial", "cancel"]):
            with self.subTest(events=events), self.assertRaises(ValueError):
                c.check_sequence([dict(rows[0], events=events), rows[1]], self.contract)
        for key, value in (("attempt", rows[0]["attempt"]), ("version", "0.40.22"),
                           ("package_sha256", "0"*64), ("request_sha256", rows[0]["request_sha256"]),
                           ("finished", 90), ("finished", 91), ("finished", False)):
            with self.subTest(key=key), self.assertRaises(ValueError):
                c.check_sequence([rows[0], {**rows[1], key: value}], self.contract)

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
