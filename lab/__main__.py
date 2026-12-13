"""Power-Sum Equations repository CLI. All paths supplied by users are relative to their cwd."""

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from .archive import ROOT, SERIES, checkout, git, require
from .history import replay
from .integrity import compare, independence
from .lifecycle import candidate, new, package
from .registry import Registry, read
from .runner import run


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="action", required=True)
    for name in [
        "list",
        "lock",
        "integrity",
        "compare",
        "route",
        "snapshot",
        "new",
        "package",
        "candidate",
        "check",
        "browser",
        "experiment",
        "serve",
        "history",
        "stage",
        "math",
    ]:
        p = sub.add_parser(name)
        if name in ("check", "experiment", "browser", "new", "package", "candidate", "stage"):
            p.add_argument("study")
        if name in (
            "check",
            "experiment",
            "browser",
            "history",
            "package",
            "candidate",
            "snapshot",
            "stage",
        ):
            p.add_argument("--out", type=Path, required=True)
        if name in ("check", "experiment", "browser", "history", "candidate"):
            p.add_argument("--cff", type=Path)
            p.add_argument("--browser", type=Path)
        if name == "history":
            p.add_argument(
                "--group", default="all", choices=["verify", "r3-003", "r3-004", "r3-005", "all"]
            )
        if name == "serve":
            p.add_argument("--port", type=int, default=8765)
        if name == "route":
            p.add_argument("--base")
        if name == "math":
            p.add_argument("args", nargs=argparse.REMAINDER)
    a = ap.parse_args()
    name = a.action
    if name == "snapshot":
        return checkout(a.out.resolve())
    cff = a.cff.resolve() if getattr(a, "cff", None) else None
    browser = a.browser.resolve() if getattr(a, "browser", None) else None
    if name == "history":
        require(browser and cff, "--browser and --cff required")
        return replay(a.out.resolve(), cff, browser, a.group)
    if name == "new":
        return new(a.study)
    r = Registry(refresh=name == "lock")
    if name == "lock":
        return
    if name == "list":
        for sid in sorted(r.units):
            print(sid, r.pins[sid]["identity"])
    if name == "route":
        changed = []
        if a.base and git("rev-parse", "--is-shallow-repository").strip() == b"false":
            try:
                changed = (
                    git("diff", "--name-only", "-z", "--no-renames", a.base + "...HEAD")
                    .decode()
                    .split("\0")[:-1]
                )
            except subprocess.CalledProcessError:
                pass
        print(json.dumps(r.route(changed)))
    if name == "integrity":
        for key, owner in r.owners.items():
            r.get(owner, key)
        require(set(SERIES) <= r.units.keys(), "missing study")
        print(independence(r))
        from .migration import ledger

        print(ledger(r))
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "workspace"
            r.stage(path, SERIES, history=False)
            subprocess.run(
                [sys.executable, "verification/check_repository.py"], cwd=path, check=True
            )
    if name == "compare":
        result = compare(r)
        require(result == read(ROOT / "archive/math.json"), "math catalogue divergence")
        print(len(result["datasets"]), result["primary_rows"], len(result["propositions"]))
    if name == "stage":
        print(r.stage(a.out.resolve(), [a.study]))
    if name == "package":
        return package(r, a.study, a.out)
    if name == "candidate":
        return candidate(r, a.study, a.out.resolve(), cff, browser)
    if name in ("serve", "math"):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "data"
            module = "operations"
            if name == "math" and a.args and a.args[0] in ("map", "search"):
                module = "operations." + a.args.pop(0) + "_cli"
            r.stage(path, SERIES, history=module == "operations.search_cli")
            if name == "serve":
                subprocess.run(
                    [sys.executable, "analysis/serve.py", "--port", str(a.port)],
                    cwd=path,
                    check=True,
                )
            else:
                subprocess.run(
                    [sys.executable, "-P", "-m", module, *a.args],
                    env=dict(os.environ, PYTHONPATH=str(path)),
                    check=True,
                )
    if name in ("check", "experiment", "browser"):
        for sid in sorted(set(r.units) - {"shared"}) if a.study == "all" else [a.study]:
            if name == "browser" and not r.units[sid]["browser"]:
                continue
            receipt = run(r, sid, name, a.out / sid, cff=cff, browser=browser)
            print(sid, name, receipt["status"], len(receipt["steps"]), flush=True)


if __name__ == "__main__":
    main()
