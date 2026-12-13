"""Aggregate local acceptance evidence without depending on where a run was stored."""

import argparse
from pathlib import Path

from .archive import BASE, ROOT, SERIES, require
from .registry import Registry, read, write
from .runner import artifacts


def collect(folder, registry, group, sid):
    z = read(folder / "receipt.json")
    require(
        z["status"] == "PASS" and artifacts(folder) == z["artifacts"],
        f"incomplete evidence: {folder}",
    )
    if group == "historical":
        require(z["commit"] == BASE and z["group"] == sid, sid)
        expected = read(ROOT / "archive/workflows.json")[sid]["commands"]
    else:
        require(
            z["identity"] == registry.pins[sid]["identity"]
            and z["action"] == group
            and z["study"] == sid,
            sid,
        )
        expected = registry.units[sid][group]
    steps = z["steps"]
    require(len(steps) == len(expected) and steps, sid)
    for spec, step in zip(expected, steps, strict=True):
        require(step["log_sha256"] in z["artifacts"].values(), "log binding")
        require(
            len(spec) == len(step["command"])
            and all(
                a == b or a.startswith(("{out}", "{browser}", "{cff}", "$RUNNER_TEMP"))
                for a, b in zip(spec, step["command"], strict=True)
            ),
            "unexpected command",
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
            else [s for s in SERIES if r.units[s][group]]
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
