"""Recompute the static review from retained data. Standard library only, no extraction."""
from pathlib import Path
from hashlib import sha256
from itertools import combinations
import json
import tarfile

here = Path(__file__).resolve().parent
base = here.parent
repo = base.parents[2]
old = base / "upstream-comparison"
new = base / "windows-release-0.40.23-2026-12-18"
disk = base / "installed-comparison-2026-12-18"
candidate = base / "candidate-0.40.22-v1"
a, b, c = versions = ("0.40.19", "0.40.22", "0.40.23")
inputs = {}

def sha(data):
    return sha256(data).hexdigest()

def require(ok, detail):
    if not ok:
        raise ValueError(detail)

def checked(path, expected):
    raw = path.read_bytes()
    require(sha(raw) == expected, path.name)
    inputs[path.relative_to(repo).as_posix()] = expected
    return raw

def pinned(path, digest):
    return json.loads(checked(path, digest))

def inventory(folder, digest):
    rows = checked(folder / "evidence.sha256", digest).decode().splitlines()
    return {name: h for h, name in (line.split("  ", 1) for line in rows)}

prior = pinned(candidate / "candidate.json", "82dc132eaccb034ccc54474f6563e119283c5195e407f1ff3cfac25fbbb25963")
checked(repo / "src/pilot/subtasks/_qwen_qualification.py",
        "6d21a166b1a12f8e2e848558001b9d0843c5c1820d9125d54fc3b2a6d1b410b5")
for name, digest in prior["review_sha256"].items():
    checked(old / name, digest)
for name, digest in prior["baseline"]["input_sha256"].items():
    checked(repo / name, digest)
manifest = json.loads((old / "source-manifest.json").read_bytes())
functions = json.loads((old / "function-comparison.json").read_bytes())["functions"]
new_hash = inventory(new, "d8c3b36d942e3b4c31c1088b20d204e0dafd59eb7731bb7963c0a1fe5ff92b9b")
disk_hash = inventory(disk, "af93623ba5dfaccca6df21fa11fbb8f4a701362d131ad62a906bdd5b0ed2b602")
source = pinned(new / "source-manifest.json", new_hash["source-manifest.json"])
expected = pinned(new / "expected-images.json", new_hash["expected-images.json"])
comparison = pinned(new / "installed-comparison.json", new_hash["installed-comparison.json"])
observed = pinned(disk / "comparison.json", disk_hash["comparison.json"])
require(comparison["observation_sha256"] == disk_hash["comparison.json"] and
        comparison["package_sha256"] == expected["sha256"] and
        comparison["commit"] == source["commit"] and comparison["all_checks_passed"] is True,
        "Release binding")
observations = {x["path"]: x["observed"] for x in observed["images"]}
images = {x["path"]: x["sha256"] for x in expected["expected_images"]}
require(len(images) == len(observations) == 5 and all(
    observations[p]["sha256"] == observations[p]["repeat_sha256"] == h for p,h in images.items()),
    "Retained disk set")
archives = dict(manifest["archives"])
archives[c] = {k: source[k] for k in archives[b]}
trees, hashes = {}, {}
for v in versions:
    meta = archives[v]
    folder = new if v == c else old
    path = folder / meta["filename"]
    checked(path, meta["sha256"])
    require(path.stat().st_size == meta["bytes"], v)
    tree = {}
    with tarfile.open(path, "r|gz") as tar:
        for m in tar:
            if m.isdir():
                continue
            root, sep, key = m.name.partition("/")
            require(root == "ollama-" + meta["commit"] and sep and key and m.isfile()
                    and key not in tree and ".." not in key.split("/"), m.name)
            tree[key] = tar.extractfile(m).read()
    require(len(tree) == meta["regular_files"] and
            tree["LLAMA_CPP_VERSION"].decode().strip() == meta["llama_cpp_tag"], v)
    trees[v] = tree
    hashes[v] = {p:sha(data) for p,data in tree.items()}
require(hashes[c] == source["file_sha256"], "0.40.23 complete manifest")
for p, info in manifest["files"].items():
    for v in (a,b):
        require(hashes[v][p] == info[v]["sha256"], p)

def delta(x, y):
    left, right = hashes[x], hashes[y]
    return {"added":sorted(right.keys()-left.keys()), "removed":sorted(left.keys()-right.keys()),
            "modified":sorted(p for p in left.keys() & right.keys() if left[p] != right[p])}

changes = {}
for x,y in combinations(versions, 2):
    paths = delta(x,y)
    changes[x+" to "+y] = dict(counts={k:len(ps) for k,ps in paths.items()}, paths=paths)
require(changes[a+" to "+b]["counts"] == manifest["regular_file_content_changes"], "Old totals")
focus = set(manifest["files"]) | {
    "llm/llama_binary.go", "model/renderers/image_tags.go", "model/renderers/json.go",
    "middleware/openai_test.go", "api/tool_arguments.go", "internal/toolargs/source.go",
    "internal/toolargs/ordered.go", "types/model/config.go", ".github/workflows/release.yaml",
    "mlxrunner/model/qwen3_5/qwen3_5.go", "MLX_VERSION", "server/show_safetensors.go",
    "server/create.go", "scripts/build_windows.ps1"}
require(focus <= hashes[c].keys(), "Unknown reviewed file")
review_files = {p:{v:hashes[v].get(p) for v in versions} for p in sorted(focus)}

def span(v, path, name):
    lines = trees[v][path].splitlines(keepends=True)
    starts = [i for i,l in enumerate(lines) if l.startswith(b"func ") and b" "+name.encode()+b"(" in l]
    if not starts:
        return None
    require(len(starts)==1, (v,path,name))
    begin = starts[0]
    end = next(i for i in range(begin+1,len(lines)) if lines[i].rstrip()==b"}")
    require(not any(line.startswith(b"func ") for line in lines[begin+1:end]), name)
    data = b"".join(lines[begin:end+1])
    return dict(lines=[begin+1,end+1], sha256=sha(data))

def compare(path, name):
    values = {v:span(v,path,name) for v in versions}
    require(values[c] is not None, name)
    return dict(path=path,function=name, versions=values,
                identical_all=len({val["sha256"] if val else None for val in values.values()})==1)

tracked = []
for item in functions:
    row = compare(item["path"],item["function"])
    for v in (a,b):
        require(all(item[v][k] == row["versions"][v][k] for k in ("lines","sha256")),item["function"])
    tracked.append(row)
extra = [compare(p,fn) for p, names in {
    "server/routes.go":["ChatHandler","ShowHandler","localServingContextLength","llamaServerConfigForModel"],
    "llm/llama_server.go":["Chat","streamIncompleteError","llamaServerStreamEventError","completionPrompt"],
    "llm/llama_binary.go":["llamaCppBinaryCandidates"], "model/parsers/qwen35.go":["Init"],
    "middleware/openai.go":["ChatMiddleware"], "openai/openai_test.go":["TestFromChatRequest_MaxCompletionTokens"],
    "llm/llama_server_test.go":["TestLlamaServerStreamFailure"]
}.items() for fn in names]

# Check the exact reviewed deltas and ordering. These guards do not execute Go.
def body(row,v):
    lo, hi = row["versions"][v]["lines"]
    return b"".join(trees[v][row["path"]].splitlines(keepends=True)[lo-1:hi])

def find(rows, name):
    row, = [r for r in rows if r["function"] == name]
    return row

def replace_once(data, old, new):
    require(data.count(old)==1,old)
    return data.replace(old,new)

render = find(tracked,"Render")
request = find(tracked,"FromChatRequest")
require(replace_once(body(render,b), b"toolCall.Function.Arguments.All()",
                     b"toolargs.RenderValues(&toolCall.Function.Arguments)") == body(render,c), "Render delta")
require(replace_once(body(request,b),b"if r.MaxTokens != nil {",
    b'if r.MaxCompletionTokens != nil && *r.MaxCompletionTokens > 0 {\n'
    b'\t\toptions["num_predict"] = *r.MaxCompletionTokens\n\t} else if r.MaxTokens != nil {')
    == body(request,c), "Limit precedence delta")
for v in versions:
    chat = body(find(extra,"ChatHandler"),v)
    order = [chat.index(token) for token in (b"scheduleRunnerForModel(",b"chatPrompt(",
             b"if req.DebugRenderOnly {",b"RenderedTemplate: prompt",b"r.Completion(")]
    require(order == sorted(order) and b"return" in chat[order[3]:order[4]], "Debug ordering")
    require(b"emitEmptyThinkOnNoThink: true" in trees[v]["model/renderers/renderer.go"] and
            b'options["num_predict"] = *r.MaxTokens' in body(request,v), "Framing or bound")
    require(b"DebugRenderOnly: r.DebugRenderOnly" in body(request,v), "Debug forwarding")

fixture = base.parent / "qwen-native-render-repair-2026-12-12" / "fixtures.json"
cases = pinned(fixture,prior["fixture_sha256"])["cases"]
require([case["id"] for case in cases] == ["qr-p01","qr-p02"],"Fixture set")
controls = []
for case,receipt in zip(cases,prior["offline_receipts"],strict=True):
    prompt = case["prompt"]
    # Both controls have non-whitespace edges. Preserve interior Unicode byte for byte.
    require(prompt.startswith("Judge ") and prompt.endswith("YES or NO:"), "Control trim domain")
    frame = "<|im_start|>user\n" + prompt + "<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n"
    payload = dict(model=prior["judge_identity"]["model"],messages=[dict(role="user",content=prompt)],
                   max_tokens=32,temperature=0.001,reasoning_effort="none",_debug_render_only=True)
    wire = json.dumps(payload,sort_keys=True,separators=(",",":")).encode()
    require(case["id"]==receipt["fixture"] and frame==case["expected_frame"] and
            sha(prompt.encode())==receipt["prompt_sha256"] and sha(wire)==receipt["request_sha256"] and
            sha(frame.encode())==case["receipt"]["framed_prompt_sha256"]==receipt["frame_sha256"] and
            len(frame.encode())==receipt["frame_bytes"] and
            case["receipt"]["prompt_tokens"]==receipt["offline_prompt_tokens"],case["id"])
    controls.append(dict(fixture=case["id"], request_sha256=sha(wire),frame_sha256=sha(frame.encode()),
                         frame_bytes=len(frame.encode()),prior_offline_tokens=receipt["offline_prompt_tokens"]))
print(json.dumps(dict(scope="Static comparison only. No upstream code execution, tokenizer run or runtime evidence.",
    method="Regular-file bytes by relative path. Function declaration through first unindented closing brace inclusive. Missing values are null.",
    inputs_sha256=inputs,archives=archives,changes=changes,selected_file_sha256=review_files,
    previously_tracked=tracked,additional=extra,fixture_reconstruction=controls,
    installed_hashes_rechecked_from_records=images),indent=2))
