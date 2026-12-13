"""Aggregate local acceptance evidence without depending on where a run was stored."""

import argparse
from pathlib import Path

from .archive import BASE, ROOT, git, require
from .registry import Registry, read, write
from .runner import artifacts


def collect(folder, registry, group, sid):
    z = read(folder / "receipt.json")
    import re
    import tempfile
    from dataclasses import asdict

    from .products import validate
    from .registry import sha
    from .runner import Budget, identity, revision, tally
    from .tables import equal, measured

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
    steps = z["steps"]
    if group == "historical":
        require(z["schema"] == "historical-3" and z["commit"] == BASE and z["group"] == sid, sid)
        cmds = read(ROOT / "archive/workflows.json")[sid]["commands"]
        expected = [
            [
                v.replace("$RUNNER_TEMP/cff-schema.json", params["cff"])
                .replace(
                    "$RUNNER_TEMP/chrome-headless-shell-linux64/chrome-headless-shell",
                    params["browser"],
                )
                .replace("$RUNNER_TEMP", params["out"])
                for v in cmd
            ]
            for cmd in cmds
        ]
    else:
        require(
            z["schema"] == "receipt-3" and z["action"] == group and z["budget"] == asdict(Budget()),
            sid,
        )
        for k, v in identity(registry, sid).items():
            equal(z[k], v, k)
        spec = registry.units[sid]
        plan = spec["results"]
        expected = [[v.format(**params) for v in cmd] for cmd in spec[group]]
        needed = {f"{i:02}.log" + suffix for i in range(len(expected)) for suffix in ("", ".json")}
        if group == "experiment":
            needed.update("product/" + k for k in plan["files"])
            if plan["method"] == "oracle":
                needed.update(["verify.log", "expected.log"])
        else:
            needed.update(plan[group])
        require(needed == set(actual), "unexpected evidence files")
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / "projection"
            projection = registry.stage(base, [sid])
            require(projection == z["projection"], "projection mismatch")
            if group == "experiment":
                from .runner import files

                result = validate(
                    registry, sid, folder, projection, base, files(base, workspace=True)
                )
                equal(z["validation"], result, "product validation")
                equal(z["matched_primary_rows"], result["primary"], "coverage")
                if plan["method"] != "stdout":
                    emitted = {}
                    for step in steps:
                        require(step["received"] == sha(emitted), "handoff")
                        emitted.update(step["emitted"])
                    equal(
                        emitted,
                        {plan["root"] + "/" + k: h for k, h in result["files"].items()},
                        "emitted product",
                    )
        measured_files = tally(folder, Budget())
        equal(z["physical_lines"], measured_files["physical_lines"], "rows")
        equal(
            z["bytes"],
            measured_files["bytes"]
            - sum((folder / k).stat().st_size for k in ("receipt.json", "binding.json")),
            "bytes",
        )
    require(len(steps) == len(expected) and steps, sid)
    for i, (cmd, step) in enumerate(zip(expected, steps, strict=True)):
        log = f"{sid}-{i}.log" if group == "historical" else f"{i:02}.log"
        require(
            step["run_id"] == z["run_id"]
            and step["log"] == log
            and step["log_sha256"] == actual[log],
            "log binding",
        )
        equal(
            read(folder / (log + ".json")),
            {
                "run_id": z["run_id"],
                "revision": revision(registry),
                "subject": sid,
                "projection": BASE if group == "historical" else z["projection"],
                "step_sha256": sha(step),
            },
            "step receipt",
        )
        require(cmd == step["command"] and all(cmd), "unexpected command")
        for metric in ("seconds", "cpu", "rss_bytes"):
            measured(step[metric])
    require(
        artifacts(folder) == claimed
        and read(folder / "receipt.json") == dict(z, artifacts=claimed),
        "changed evidence",
    )
    return dict(
        steps=len(steps),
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
    for group in ["historical", "check", "browser", "experiment"]:
        subjects = (
            list(read(ROOT / "archive/workflows.json"))
            if group == "historical"
            else [s for s in r.units if s != "shared" and r.units[s][group]]
        )
        g = results[group] = {s: collect(args.root / group / s, r, group, s) for s in subjects}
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
    require(not args.out.exists(), "refuse overwrite")
    write(args.out, results)


if __name__ == "__main__":
    main()
