"""Replay the published finite checks in disposable directories."""

import argparse
import hashlib
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
POINTS = "kits/r4-004/points.csv"
EXTRA = {
    "P01": (),
    "P02": (),
    "P03": ("extra_checks.py", "crosscheck.cpp", "points.csv.sha256"),
    "P15": ("minima.cpp", "range.csv", "primitive.csv", "other15.py", "other15.txt"),
    "P16": ("K.csv", "cases.py", "other16.cpp", "other16.txt"),
    "P17": ("independent_audit.py", "independent_audit.txt"),
    "P18": (
        "audit.py",
        "audit.txt",
        "blocks.cpp",
        "candidate_counts.py",
        "compare.py",
        "exact.cpp",
        "flexible.py",
        "flexible.txt",
        "half.cpp",
        "orbit.cpp",
        "orbit.sh",
        "orbit.txt",
        "run.sh",
        "shifts.py",
        "shifts.txt",
        "small.py",
        "small.txt",
    ),
}


def sources(root=ROOT, papers=None):
    """Check the full manifest by default, or just the requested papers' inputs."""
    selected = set(EXTRA if papers is None else papers)
    if not selected <= EXTRA.keys():
        raise ValueError("unknown paper")
    paths = {
        f"{paper}/{name}": paper
        for paper, extras in EXTRA.items()
        if paper in selected
        for name in ("verify.py", "expected.txt", *extras)
    }
    inputs = {paper: {} for paper in selected}
    for line in (root / "SHA256SUMS").read_text(encoding="ascii").splitlines():
        digest, path = line.split("  ", 1)
        owner = path.partition("/")[0]
        if selected != EXTRA.keys() and owner not in selected:
            continue
        if path not in paths:
            raise ValueError(f"unexpected or duplicate input: {path}")
        data = (root / path).read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"SHA256 mismatch: {path}")
        inputs[paths.pop(path)][Path(path).name] = data
    if paths:
        raise ValueError(f"missing inputs: {sorted(paths)}")
    if "P03" in selected:
        from lab.registry import resources

        data = resources(root.parent, "r4-004", [POINTS])[POINTS].read_bytes()
        checksum = hashlib.sha256(data).hexdigest() + "  points.csv\n"
        if inputs["P03"].pop("points.csv.sha256") != checksum.encode("ascii"):
            raise ValueError(f"SHA256 mismatch: {POINTS}")
        inputs["P03"]["points.csv"] = data
    return inputs


def compare(name, actual, expected):
    if actual != expected:
        raise ValueError(f"output differs from {name}")


def replay_p18(tmp, data, audit):
    # The published scripts compile their own C++ helpers and compare the logs.
    # Prefer the active virtual environment and keep inherited Python options out.
    env = {
        "PATH": os.pathsep.join(
            (str(Path(sys.executable).parent), os.environ.get("PATH", os.defpath))
        ),
        "PYTHONNOUSERSITE": "1",
    }
    args = ["sh", "run.sh"]
    if audit:
        args.append("audit")
    subprocess.run(args, cwd=tmp, env=env, check=True)
    subprocess.run(["sh", "orbit.sh"], cwd=tmp, env=env, check=True)
    # candidate_counts imports the staged verify.py and checks all eight digests.
    subprocess.run([sys.executable, "-Es", "candidate_counts.py"], cwd=tmp, check=True)
    actual = subprocess.check_output([sys.executable, "-I", "small.py"], cwd=tmp)
    compare("small.txt", actual, data["small.txt"])


def replay(paper, data, audit):
    with tempfile.TemporaryDirectory(prefix=f"{paper}-") as tmp:
        for name, content in data.items():
            (Path(tmp) / name).write_bytes(content)

        if paper == "P18":
            replay_p18(tmp, data, audit)
            return

        def run(*args):
            return subprocess.check_output(args, cwd=tmp)

        def python(script):
            # Published verifiers use assert. Ignore PYTHONOPTIMIZE and user paths.
            return run(sys.executable, "-I", script)

        def build(name):
            run("c++", "-std=c++17", "-O2", name + ".cpp", "-o", name)

        if paper == "P15":
            build("minima")
        compare("expected.txt", python("verify.py"), data["expected.txt"])
        if paper == "P03":
            python("extra_checks.py")
            build("crosscheck")
            compare("points.csv", run("./crosscheck"), data["points.csv"])
        if paper == "P15" and audit:
            compare("other15.txt", python("other15.py"), data["other15.txt"])
        if paper == "P16" and audit:
            build("other16")
            result = python("cases.py") + run("./other16")
            compare("other16.txt", result, data["other16.txt"])
        if paper == "P17":
            compare(
                "independent_audit.txt",
                python("independent_audit.py"),
                data["independent_audit.txt"],
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--audit",
        action="store_true",
        help="also run NumPy checks for P15/P16 and the SymPy check for P18",
    )
    parser.add_argument(
        "papers", nargs="*", metavar="ID", help=", ".join(EXTRA) + " (default: all)"
    )
    args = parser.parse_args()
    unknown = set(args.papers) - EXTRA.keys()
    if unknown:
        parser.error(f"unknown papers: {sorted(unknown)}")
    inputs = sources(papers=args.papers or None)
    for paper in args.papers or EXTRA:
        print(f"{paper}: running", flush=True)
        replay(paper, inputs[paper], args.audit)
        print(f"{paper}: PASS", flush=True)


if __name__ == "__main__":
    if not __package__:
        sys.path.insert(0, str(ROOT.parent))
    main()
