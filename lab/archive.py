"""Historical identities are rooted in Git objects, never the live layout."""

import hashlib
import sys
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = "7e71cd513602f7ad62f08b4097acfd601d88c39f"
TREE = "0c41ab98e2c42d5dbe231594c34689240341f963"
SERIES = [
    *(f"phase-{i}" for i in range(6)),
    "r4-001",
    *(f"r3-{i:03}" for i in range(1, 6)),
]


def git(*args, root=ROOT):
    return subprocess.check_output(["git", "--no-replace-objects", *args], cwd=root)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def blobs():
    require(git("rev-parse", BASE + "^{tree}").decode().strip() == TREE, "V1 tree")
    records = git("ls-tree", "-rz", BASE).split(b"\0")[:-1]
    names = {}
    for line in records:
        meta, path = line.split(b"\t", 1)
        mode, kind, oid = meta.decode().split()
        require(kind == "blob", "unexpected tree entry")
        names[path.decode()] = (mode, oid)
    data = subprocess.run(
        ["git", "--no-replace-objects", "cat-file", "--batch"],
        cwd=ROOT,
        input="".join(h + "\n" for _, h in names.values()).encode(),
        check=True,
        capture_output=True,
    ).stdout
    offset = 0
    results = {}
    for key, (mode, oid) in names.items():
        head, offset_end = data.index(b"\n", offset), offset
        h, kind, n = data[offset_end:head].decode().split()
        offset = head + int(n) + 2
        raw = data[head + 1 : offset - 1]
        require(
            h == oid
            and kind == "blob"
            and hashlib.sha1(b"blob " + n.encode() + b"\0" + raw).hexdigest() == oid,
            key,
        )
        results[key] = (mode, oid, raw)
    require(
        len(results) == 921 and sum(len(v[2]) for v in results.values()) == 39307668,
        "V1 inventory",
    )
    return results


def validate():
    from .strict import load_json

    index = load_json((ROOT / "archive/index.json").read_bytes())
    revisions = (
        git("rev-list", "--first-parent", "--reverse", BASE).decode().splitlines()[1:]
    )
    for study, commit, entry in zip(SERIES, revisions, index, strict=True):
        require((study, commit) == (entry["study"], entry["commit"]), study)
        require(
            git("rev-parse", commit + "^{tree}").decode().strip() == entry["tree"],
            study,
        )
        require(
            git("rev-parse", entry["reviewed"] + "^{tree}").decode().strip()
            == entry["tree"],
            study,
        )
    return blobs()


def checkout(dest: Path):
    validate()
    git("clone", "-q", "--no-local", "--no-checkout", str(ROOT), str(dest))
    git("checkout", "-q", "--detach", BASE, root=dest)
    for name, (_, _, raw) in blobs().items():
        require((dest / name).read_bytes() == raw, name)
    subprocess.run(
        [sys.executable, "verification/import_r3_001_history.py"], cwd=dest, check=True
    )
