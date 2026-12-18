"""Static v0.40.23 archive verification. No extraction, imports from archives or network."""
import hashlib
import json
from pathlib import Path
import tarfile

root = Path(__file__).resolve().parent
rev = "eaa0a17dfbf61ef062452e45f676c4d8ccc30803"
archive = root / "v0.40.23.tar.gz"
commit = json.loads((root / "commit.json").read_bytes())
ref = json.loads((root / "tag.json").read_bytes())
if not (ref["ref"] == "refs/tags/v0.40.23" and ref["object"]["type"] == "commit"
        and ref["object"]["sha"] == commit["sha"] == rev and commit["verification"]["verified"] is True):
    raise ValueError("Tag or commit verification")
def sha(data):
    return hashlib.sha256(data).hexdigest()

def git(kind, data):
    return hashlib.sha1(kind + b" " + str(len(data)).encode() + b"\0" + data).digest()

def tree(entries):
    def key(name):
        return name + (b"/" if isinstance(entries[name], dict) else b"")
    data = bytearray()
    for name in sorted(entries, key=key):
        entry = entries[name]
        mode, oid = (b"40000", tree(entry)) if isinstance(entry, dict) else entry
        data.extend(mode + b" " + name + b"\0" + oid)
    return git(b"tree", data)

digest = sha(archive.read_bytes())
if digest != "d91c61e2797732eda971633009811dc0c4546c785e0634dd0ddd99e4d06bf86c":
    raise ValueError("Archive bytes changed")
entries = {}
files = {}
backend = None
with tarfile.open(archive, mode="r|gz") as tar:
    for member in tar:
        prefix, *parts = member.name.split("/")
        if prefix != "ollama-" + rev or any(p in ("", ".", "..") for p in parts):
            raise ValueError(member.name)
        if member.isdir():
            continue
        if not (parts and member.isfile() and member.size <= 100_000_000):
            raise ValueError(member.name)
        parent = entries
        for component in parts[:-1]:
            parent = parent.setdefault(component.encode(), {})
        name = parts[-1].encode()
        path = "/".join(parts)
        if name in parent:
            raise ValueError("Duplicate path")
        data = tar.extractfile(member).read()
        if len(data) != member.size:
            raise ValueError(path)
        mode = b"100755" if member.mode & 0o100 else b"100644"
        parent[name] = (mode, git(b"blob", data))
        files[path] = sha(data)
        if path == "LLAMA_CPP_VERSION":
            backend = data.decode("ascii").strip()
oid = tree(entries).hex()
if oid != commit["tree"]["sha"] or not commit["verification"]["payload"].startswith("tree " + oid + "\n"):
    raise ValueError("Reconstructed Git tree mismatch " + oid)
if backend != "b13269":
    raise ValueError("Unexpected backend pin")
print(json.dumps(dict(repository="https://github.com/ollama/ollama", tag="v0.40.23",
    origin="https://codeload.github.com/ollama/ollama/tar.gz/" + rev,
    filename=archive.name, bytes=archive.stat().st_size, sha256=digest, commit=rev,
    github_commit_verified=True, git_tree_sha1=oid, tree_reconstructed=True,
    regular_files=len(files), llama_cpp_tag=backend, file_sha256=files), indent=2))
