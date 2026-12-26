"""Power-Sum Equations repository CLI. All paths supplied by users are relative to their cwd."""

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from .core import ROOT, SERIES, git, require
from .integrity import compare, independence
from .lifecycle import candidate, new, package
from .registry import Registry, commit_projection, resources
from .runner import run


def stage_math(dest, module, root=ROOT):
    """Project only the CLI's registered inputs. Search also needs a Git identity."""
    keys = {
        "operations/__init__.py",
        "powersum/__init__.py",
        "powersum/model.py",
        "powersum/v2.py",
    }
    keys.update(
        {
            "operations": {
                "operations/__main__.py",
                "powersum/local_v2.py",
                "powersum/modular.py",
                "verification/__init__.py",
                "verification/certificate_checker.py",
            },
            "operations.map_cli": {
                "operations/map_cli.py",
                "powersum/maps.py",
                "datasets/known-solutions.csv",
            },
            "operations.search_cli": {
                "lab/__init__.py",
                "lab/strict.py",
                "operations/search_cli.py",
                "operations/search_runs.py",
                "powersum/search.py",
                "verification/__init__.py",
                "verification/search_checker.py",
                "verification/subject_contract.py",
            },
        }[module]
    )
    dest.mkdir(exist_ok=False)
    for key, source in resources(root, "shared", keys).items():
        target = dest / key
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(source.read_bytes())
    if module == "operations.search_cli":
        commit_projection(dest, root)


def math_cli(args):
    module = "operations"
    if args and args[0] in ("map", "search"):
        module += "." + args.pop(0) + "_cli"
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "data"
        stage_math(path, module)
        env = dict(os.environ, PYTHONPATH=str(path))
        if module == "operations.search_cli":
            env["PSLAB_SOURCE_REVISION"] = git("rev-parse", "HEAD").decode().strip()
        subprocess.run([sys.executable, "-P", "-m", module, *args], env=env, check=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="action", required=True)
    for name in [
        "list",
        "integrity",
        "compare",
        "route",
        "new",
        "package",
        "candidate",
        "check",
        "browser",
        "experiment",
        "serve",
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
            "package",
            "candidate",
            "stage",
        ):
            p.add_argument("--out", type=Path, required=True)
        if name in ("check", "experiment", "browser", "candidate"):
            p.add_argument("--cff", type=Path)
            p.add_argument("--browser", type=Path)
        if name == "serve":
            p.add_argument("--port", type=int, default=8765)
        if name == "route":
            p.add_argument("--base")
            p.add_argument("--batches", action="store_true")
        if name == "math":
            p.add_argument("args", nargs=argparse.REMAINDER)
    a = ap.parse_args()
    name = a.action
    cff = a.cff.resolve() if getattr(a, "cff", None) else None
    browser = a.browser.resolve() if getattr(a, "browser", None) else None
    if name == "new":
        return new(a.study)
    if name == "math":
        return math_cli(a.args)
    r = Registry()
    if name == "list":
        for sid in sorted(r.units):
            print(sid, r.pins[sid]["identity"])
    if name == "route":
        selected = r.affected(a.base)
        print(json.dumps(r.batches(selected) if a.batches else selected))
    if name == "integrity":
        for key, owner in r.owners.items():
            r.get(owner, key)
        require(set(SERIES) <= r.units.keys(), "missing study")
        print(independence(r))
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "workspace"
            r.stage(path, SERIES, history=False)
            subprocess.run(
                [sys.executable, "verification/check_repository.py", str(r.root)],
                cwd=path,
                check=True,
            )
    if name == "compare":
        result = compare(r)
        print(len(result["datasets"]), result["primary_rows"], len(result["propositions"]))
    if name == "stage":
        print(r.stage(a.out.resolve(), [a.study]))
    if name == "package":
        return package(r, a.study, a.out)
    if name == "candidate":
        return candidate(r, a.study, a.out.resolve(), cff, browser)
    if name == "serve":
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "data"
            r.stage(path, SERIES, history=False)
            subprocess.run(
                [sys.executable, "analysis/serve.py", "--port", str(a.port)],
                cwd=path,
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
