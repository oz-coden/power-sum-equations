"""Local study registration, reproducible release candidates and reader kits."""

import re
import zipfile
from pathlib import Path

from .core import ROOT, digest, git, require
from .execution import files
from .integrity import independence
from .registry import Registry, write
from .runner import run
from .strict import canonical_json_bytes


def new(sid, root=ROOT):
    require(re.fullmatch("[a-z][a-z0-9-]{0,62}", sid), "study id")
    require(sid != "all", "reserved study ID")
    r = Registry(root)
    require(sid not in r.units, "already registered")
    base = root / "studies" / sid
    base.mkdir(parents=True, exist_ok=False)
    src = {
        "plan.json": '{"scope":"fixture", "values":[2,3,5]}\n',
        "README.md": "# Fixture\n\nRun `python produce.py` and `python oracle.py` in this directory.\n",
        "produce.py": """from pathlib import Path
import json

plan = json.loads(Path(__file__).with_name("plan.json").read_bytes())
out = Path("generated")
out.mkdir()
(out / "values.json").write_text(json.dumps([x**2 for x in plan["values"]]))
""",
        "oracle.py": """from pathlib import Path
import json, sys, hashlib

xs = json.loads(Path(__file__).with_name("plan.json").read_bytes())["values"]
if type(xs) is not list or any(type(x) is not int for x in xs):
    raise ValueError("invalid input")
expected = [x*x for x in xs]
if sys.argv[1:] == ["--expected"]:
    print(json.dumps({"values.json": expected}))
else:
    raw = Path("generated/values.json").read_bytes()
    ys = json.loads(raw)
    if type(ys) is not list or any(type(y) is not int for y in ys) or ys != expected:
        raise ValueError("incorrect square")
    print(json.dumps({"values.json": hashlib.sha256(raw).hexdigest()}))
""",
    }
    for name, body in src.items():
        (base / name).write_text(body)
    # The namespace is independent of the physical folder.
    keys = {f"kits/{sid}/{k}": k for k in src}

    def entry(name):
        return ["python", f"kits/{sid}/{name}"]

    manifest = dict(
        id=sid,
        version="1.0.0",
        requires=[],
        resources=keys,
        results=dict(
            method="oracle",
            root="generated",
            files={"values.json": "integers"},
            verify=entry("oracle.py"),
            check=[],
            browser=[],
            handoff=[],
        ),
        experiment=[entry("produce.py")],
        browser=[],
        package=list(keys),
    )
    write(base / "study.json", manifest)
    write(root / "registry/locations.json", r.index | {sid: f"studies/{sid}/study.json"})
    Registry(root, refresh=True)


def package(r, sid, target):
    contents = {key: r.get(sid, key) for key in r.units[sid]["package"]}
    require(contents, "no reader kit declared")
    for k in (
        "docs/licensing.md",
        "LICENSE.md",
        "CITATION.cff",
        "LICENSES/CC-BY-4.0.md",
        "LICENSES/MIT.txt",
    ):
        if k in r.files:
            contents[k] = r.get(r.owners[k], k)
    # The published kits declare self-contained Python examples. Keep the
    # manifest order so a generated kit runs its producer before its verifier.
    scripts = [k for k in r.units[sid]["package"] if k.endswith(".py")]
    require(scripts, "standalone script required")
    instructions = [
        "# Reproducing the finite examples",
        "",
        "Python 3.12. Extract the archive. Run from its root.",
        "",
        "These programs reproduce finite examples only. The data retain their original provenance.",
        "AI assisted research, implementation and review. Human peer review and priority",
        "are not established by these checks. See provenance.json for the study ID,",
        "repository revision and SHA-256 digests.",
        "",
    ]
    for key in contents:
        if Path(key).name in {
            "README.md",
            "counterexample.md",
            "mathematics.md",
            "correction-L01.md",
        }:
            title = contents[key].decode().splitlines()[0].lstrip("# ")
            instructions.append(f"- [{title}]({key})")
    instructions.extend(["", "Run the commands in order from a fresh extraction.", ""])
    for s in scripts:
        instructions.append(f"- `(cd {Path(s).parent} && python {Path(s).name})`")
    contents["RUN.md"] = ("\n".join(instructions) + "\n").encode()
    contents["provenance.json"] = canonical_json_bytes(
        {
            "study": sid,
            "identity": r.pins[sid]["identity"],
            "source": git("rev-parse", "HEAD", root=r.root).decode().strip(),
            "files": {k: digest(raw) for k, raw in contents.items()},
        }
    )
    with zipfile.ZipFile(target, "x") as z:
        for k, raw in sorted(contents.items()):
            z.writestr(zipfile.ZipInfo(k), raw, compress_type=zipfile.ZIP_DEFLATED)


def candidate(r, sid, out, cff, browser):
    require(
        not git("status", "--porcelain", root=r.root), "commit inputs before candidate creation"
    )
    independence(r)
    out.mkdir(parents=True, exist_ok=False)
    from .measure import candidate_manifest

    recorded = {}
    for action in ("experiment", "check", "browser"):
        if action == "browser" and not r.units[sid][action]:
            continue
        run(r, sid, action, out / action, cff=cff, browser=browser)
        recorded.update({action + "/" + k: v for k, v in files(out / action).items()})
    document = candidate_manifest(out, r, sid, recorded)
    require(not git("status", "--porcelain", root=r.root), "working tree changed")
    write(out / "candidate.json", document)
