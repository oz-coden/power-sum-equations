"""Aggregate local acceptance evidence without depending on where a run was stored."""

import argparse
import math
from pathlib import Path

from .core import equal, git, require
from .execution import RECEIPT_SCHEMA, artifacts, files
from .registry import Registry, read, write


def collect(folder, registry, group, sid, seen=None):
    z = read(folder / "receipt.json")
    import re
    import tempfile
    from dataclasses import asdict

    from .contract import steps_for
    from .evidence import validate_run
    from .execution import Budget, identity, revision, tally
    from .products import validate
    from .registry import sha

    require(
        not git("status", "--porcelain", "--untracked-files=no", root=registry.root),
        "tracked files differ from revision",
    )
    claimed = z.pop("artifacts")
    actual = artifacts(folder)
    require(z["status"] == "PASS" and actual == claimed, "incomplete evidence")
    actual.pop("binding.json")
    equal(read(folder / "binding.json"), {"sha256": sha([z, actual])}, "run binding")
    require(
        re.fullmatch("[0-9a-f]{32}", z["run_id"]) and z["revision"] == revision(registry),
        "run identity",
    )
    params = z["params"]
    require(set(params) == {"out", "cff", "browser"} and Path(params["out"]).is_absolute(), "paths")
    require(
        all(type(v) is str and (not v or Path(v).is_absolute()) for v in params.values()),
        "absolute paths",
    )
    if seen is not None:
        require(z["run_id"] not in seen, "duplicate run id")
        seen.add(z["run_id"])
    steps = z["steps"]
    budget = Budget()
    equal(z["budget"], asdict(budget), "resource contract")
    require(
        z["schema"] == RECEIPT_SCHEMA and z["action"] == group and z["assessment"] == "self-check",
        sid,
    )
    info = identity(registry, sid)
    for k, v in info.items():
        equal(z[k], v, k)
    fields = set(info) | set("action assessment python platform projection".split())
    if group == "experiment":
        fields.add("validation")
    spec = registry.units[sid]
    plan = spec["results"]
    defs = steps_for(spec, group, params)
    require(
        set(z)
        == fields
        | set(
            "run_id revision params schema status steps physical_lines bytes budget elapsed_seconds".split()
        ),
        "receipt fields",
    )
    validate_run(folder, z, defs, group, sid, plan)
    elapsed = z["elapsed_seconds"]
    durations = [step["seconds"] for step in steps]
    require(
        all(type(v) in (float, int) and 0 <= v < math.inf for v in [elapsed, *durations])
        and sum(durations) <= elapsed,
        "inconsistent elapsed time",
    )
    measured_files = tally(folder, budget)
    equal(z["physical_lines"], measured_files["physical_lines"], "rows")
    equal(
        z["bytes"],
        measured_files["bytes"]
        - sum((folder / k).stat().st_size for k in ("receipt.json", "binding.json")),
        "bytes",
    )
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp) / "projection"
        projection = registry.stage(base, [sid])
        require(projection == z["projection"], "projection mismatch")
        if group == "experiment":
            result = validate(
                registry,
                sid,
                folder,
                projection,
                base,
                files(base, workspace=True),
                params=params,
            )
            equal(z["validation"], result, "product validation")
    require(
        artifacts(folder) == claimed
        and read(folder / "receipt.json") == dict(z, artifacts=claimed),
        "changed evidence",
    )
    return dict(
        steps=len(steps),
        run_id=z["run_id"],
        auxiliary=z.get("validation", {}).get("auxiliary", 0),
        cpu=round(sum(a["cpu"] for a in steps), 3),
        step_wall=round(sum(durations), 3),
        wall=round(elapsed, 3),
        peak_MiB=round(max(a["rss_bytes"] for a in steps) / 1048576, 1),
        logs=[i["log_sha256"] for i in steps],
        projection=z["projection"],
        identity=z["identity"],
        matched_primary_rows=z.get("validation", {}).get("primary", 0),
    )


def candidate_manifest(folder, registry, sid, recorded):
    """Use the same proof for a freshly built candidate and a transferred one."""
    seen = set()
    proof = {
        a: collect(folder / a, registry, a, sid, seen)
        for a in ("experiment", "check", "browser")
        if registry.units[sid][a]
    }
    actual = files(folder)
    actual.pop("candidate.json", None)
    require(actual == recorded, "candidate evidence changed")
    return dict(
        study=sid,
        identity=registry.pins[sid]["identity"],
        status="CANDIDATE",
        review="independent audit pending",
        files=recorded,
        validation=proof,
        revision=git("rev-parse", "HEAD", root=registry.root).decode().strip(),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--formal", metavar="ID|all", help="verify a downloaded formal artifact")
    args = parser.parse_args()
    r = Registry()
    results = {}
    seen = set()
    require(not args.out.exists(), "refuse overwrite")
    if args.formal and args.formal != "all":
        require(args.formal in r.units and args.formal != "shared", "unknown candidate")
        saved = read(args.root / "candidate.json")
        # Derive the inventory from the required action directories only.
        recorded = {
            a + "/" + k: v
            for a in ("experiment", "check", "browser")
            if r.units[args.formal][a]
            for k, v in files(args.root / a).items()
        }
        expected = candidate_manifest(args.root, r, args.formal, recorded)
        equal(saved, expected, "candidate mismatch")
        write(args.out, expected["validation"])
        return
    for group in ["experiment"] if args.formal else ["check", "browser", "experiment"]:
        folder = args.root if args.formal else args.root / group
        subjects = [s for s in r.units if s != "shared" and r.units[s][group]]
        require({p.name for p in folder.iterdir()} == set(subjects), "subject set")
        g = results[group] = {s: collect(folder / s, r, group, s, seen) for s in subjects}
        print(
            group,
            sum(i["steps"] for i in g.values()),
            round(sum(i["wall"] for i in g.values()), 3),
            round(sum(i["cpu"] for i in g.values()), 3),
            max(i["peak_MiB"] for i in g.values()),
        )
    write(args.out, results)


if __name__ == "__main__":
    main()
