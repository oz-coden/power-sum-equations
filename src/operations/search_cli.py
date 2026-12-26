"""Finite exact search CLI. JSON input is a canonical v2 Subject."""

import argparse, json, hashlib, os, subprocess
from pathlib import Path
from lab.strict import load_json
from powersum.v2 import Subject
from powersum.search import solve, Limits, ALGORITHMS
from . import require_distinct_paths
from .search_runs import run, atomic_write, digest


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("subject", type=Path)
    ap.add_argument("--algorithm", choices=ALGORITHMS, default="modular_dfs")
    ap.add_argument("--mode", choices=["all", "count", "minimum", "exists", "one"], default="all")
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--checkpoint", type=Path)
    ap.add_argument("--width", type=int, default=2)
    ap.add_argument("--work", type=int, default=5_000_000)
    ap.add_argument("--seconds", type=float, default=30)
    ap.add_argument("--entries", type=int, default=200_000)
    a = ap.parse_args()
    require_distinct_paths(a.subject, a.output, a.checkpoint)
    raw = a.subject.read_bytes()
    s = Subject.from_dict(load_json(raw, require_object=True))
    limits = Limits(a.work, a.seconds, a.entries)
    root = Path(__file__).resolve().parents[1]
    provenance = {
        "source_revision": os.environ.get("PSLAB_SOURCE_REVISION"),
        "projection_sha": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=root, text=True
        ).strip(),
        "authenticated": False,
    }
    # Bind the solver, its CLI, the replay checker and their local imports.
    # The projection also contains unrelated papers and is only provenance.
    hashes = {
        p: hashlib.sha256((root / p).read_bytes()).hexdigest()
        for p in [
            "lab/__init__.py",
            "lab/strict.py",
            "operations/__init__.py",
            "operations/search_cli.py",
            "powersum/__init__.py",
            "verification/__init__.py",
            "powersum/search.py",
            "operations/search_runs.py",
            "powersum/v2.py",
            "powersum/model.py",
            "verification/search_checker.py",
            "verification/subject_contract.py",
        ]
    }
    sha = digest(hashes)
    hashes["subject"] = hashlib.sha256(raw).hexdigest()
    if a.checkpoint:
        if a.mode != "all":
            raise ValueError("Checkpoint prototype supports full enumeration only")
        result = run(
            s,
            a.checkpoint,
            implementation_sha=sha,
            provenance=provenance,
            input_hashes=hashes,
            algorithm=a.algorithm,
            width=a.width,
            limits=limits,
        )
    else:
        result = solve(s, a.algorithm, mode=a.mode, limits=limits)
        result["provenance"] = {
            "implementation_sha": sha,
            "input_hashes": hashes,
            **provenance,
        }
    atomic_write(a.output, result)
    print(
        json.dumps(
            {
                "complete": result["complete"],
                "stop_reason": result["stop_reason"],
                "output": str(a.output),
            }
        )
    )


if __name__ == "__main__":
    main()
