"""Aggregate local acceptance evidence without depending on where a run was stored."""

import argparse
from pathlib import Path

from .archive import BASE, ROOT, git, require
from .registry import Registry, read, write
from .runner import artifacts


def collect(folder, registry, group, sid, seen=None):
    z = read(folder / "receipt.json")
    import re
    import tempfile
    from dataclasses import asdict

    from .contract import historical_steps, steps_for
    from .evidence import validate_run
    from .history import LIMIT
    from .products import validate
    from .registry import sha
    from .runner import Budget, identity, revision, tally
    from .tables import equal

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
    plan = None
    budget = LIMIT if group == "historical" else Budget()
    equal(z["budget"], asdict(budget), "resource contract")
    if group == "historical":
        require(z["schema"] == "historical-4" and z["commit"] == BASE and z["group"] == sid, sid)
        defs = historical_steps(sid, params)
        fields = set("commit group".split())
    else:
        require(
            z["schema"] == "receipt-4" and z["action"] == group and z["assessment"] == "self-check",
            sid,
        )
        info = identity(registry, sid)
        for k, v in info.items():
            equal(z[k], v, k)
        fields = set(info) | set("action assessment python platform projection".split())
        if group == "experiment":
            fields.update(["validation", "matched_primary_rows"])
        spec = registry.units[sid]
        plan = spec["results"]
        defs = steps_for(spec, group, params)
    require(
        set(z)
        == fields
        | set("run_id revision params schema status steps physical_lines bytes budget".split()),
        "receipt fields",
    )
    validate_run(folder, z, defs, group, sid, budget, plan)
    measured_files = tally(folder, budget)
    equal(z["physical_lines"], measured_files["physical_lines"], "rows")
    equal(
        z["bytes"],
        measured_files["bytes"]
        - sum((folder / k).stat().st_size for k in ("receipt.json", "binding.json")),
        "bytes",
    )
    if group != "historical":
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / "projection"
            projection = registry.stage(base, [sid])
            require(projection == z["projection"], "projection mismatch")
            if group == "experiment":
                from .runner import files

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
                equal(z["matched_primary_rows"], result["primary"], "coverage")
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
        wall=round(sum(a["seconds"] for a in steps), 3),
        peak_MiB=round(max(a["rss_bytes"] for a in steps) / 1048576, 1),
        logs=[i["log_sha256"] for i in steps],
        **{k: z[k] for k in ("projection", "identity", "matched_primary_rows") if k in z},
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    r = Registry()
    results = {}
    seen = set()
    for group in ["historical", "check", "browser", "experiment"]:
        subjects = (
            list(read(ROOT / "archive/workflows.json"))
            if group == "historical"
            else [s for s in r.units if s != "shared" and r.units[s][group]]
        )
        require({p.name for p in (args.root / group).iterdir()} == set(subjects), "subject set")
        g = results[group] = {
            s: collect(args.root / group / s, r, group, s, seen) for s in subjects
        }
        print(
            group,
            sum(i["steps"] for i in g.values()),
            round(sum(i["wall"] for i in g.values()), 3),
            round(sum(i["cpu"] for i in g.values()), 3),
            max(i["peak_MiB"] for i in g.values()),
        )
    require(
        sum(i.get("matched_primary_rows", 0) for i in results["experiment"].values()) == 280726,
        "reproduction coverage",
    )
    require(
        sum(i["auxiliary"] for i in results["experiment"].values()) == 11066, "auxiliary coverage"
    )
    require(not args.out.exists(), "refuse overwrite")
    write(args.out, results)


if __name__ == "__main__":
    main()
