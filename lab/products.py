"""Validate the actual product in a closed schema, both at publication and on collection."""

import csv
import io
import json
import tempfile
from pathlib import Path

from .contract import resolve
from .core import digest, equal, require
from .execution import files, isolated
from .observations import BENCHMARK_FIELDS, compare_results
from .registry import read
from .strict import load_json
from .tables import pools


def typed_product(plan, folder):
    """Decode the same bytes used for the verifier's digest, including during replay."""
    raw = {k: (folder / k).read_bytes() for k in plan["files"]}
    actual = {k: load_json(v) for k, v in raw.items()}
    for k, t in plan["files"].items():
        x = actual[k]
        require(
            {
                "integer": type(x) is int,
                "integers": type(x) is list and all(type(i) is int for i in x),
                "object": type(x) is dict,
            }[t],
            k,
        )
    return raw, actual


def oracle(plan, out, base, projection, fixed, create, params, permitted):
    raw, actual = typed_product(plan, out / "product")
    with tempfile.TemporaryDirectory() as td:
        logs = out if create else Path(td)
        # Never expose a product directory to the blind recomputation.
        scratch = Path(td) / "work"
        scratch.mkdir()
        cmd = resolve(plan["verify"], dict(params or {}, out=str(scratch)))
        isolated(
            base,
            projection,
            fixed,
            cmd + ["--expected"],
            logs / "expected.log",
            permitted=permitted,
        )
        equal(read(logs / "expected.log"), actual, "independent recomputation")
        verify = Path(td) / "verify"
        verify.mkdir()
        cmd = resolve(plan["verify"], dict(params or {}, out=str(verify)))
        isolated(
            base,
            projection,
            fixed,
            cmd,
            logs / "verify.log",
            permitted=permitted,
            handoff={"generated/" + k: v for k, v in raw.items()},
        )
        equal(read(logs / "verify.log"), {k: digest(v) for k, v in raw.items()}, "wrong target")
        for f in ["expected.log", "verify.log"]:
            equal(read(logs / f), read(out / f), f)


def validate(r, sid, out, projection, base, fixed, *, create=False, params=None):
    from .integrity import replay_rows

    plan = r.units[sid]["results"]
    folder = out / "product"
    before = files(folder)
    require(
        set(before) == set(plan["files"]) and all((folder / k).stat().st_size for k in before),
        "product set",
    )
    primary = aux = 0
    method = plan["method"]
    if method == "oracle":
        from .integrity import roles_for

        oracle(plan, out, base, projection, fixed, create, params, roles_for(r, sid)["oracle"])
    elif method == "stdout":
        for k in before:
            read(folder / k)
            require(
                (folder / k).read_bytes() == (out / Path(k).with_suffix(".log")).read_bytes(), k
            )
    elif method == "tables":
        primary = replay_rows(r, sid, folder, projection)
        m = read(folder / "manifest.json")
        aux = sum(row["rows"] for row in pools(m))
        names = {"manifest.json"} | {
            row[t] for row in m["datasets"] + pools(m) for t in ("path", "csv")
        }
        if sid.startswith("r3-"):
            names.add("execution.json")
            if sid == "r3-001":
                names.update(["calibration.json", "independent-verification.json"])
            report = execution(r, sid, folder, projection)
            size = sum((folder / k).stat().st_size for k in before)
            if sid == "r3-001":
                summary = dict(
                    status="PASS",
                    rows=report["total_rows"],
                    joint_wall_seconds=report["joint_wall_seconds"],
                )
            else:
                require(size <= 50000000, "saved byte cap")
                summary = dict(report, saved_bytes=size)
            compare_results(read(out / "00.log"), summary, "execution log")
        require(names == set(before), "unaccounted table")
    elif method == "boundary":
        boundary(r, sid, folder, projection)
        # The pinned R4 checker consumes precisely the bytes being certified.
        with tempfile.TemporaryDirectory() as td:
            inputs = {plan["root"] + "/" + k: (folder / k).read_bytes() for k in before}
            isolated(
                base,
                projection,
                fixed,
                ["python", "-m", "verification.r4_001_checker"],
                Path(td) / "check",
                handoff=inputs,
            )
            require(
                read(folder / "manifest.json")["implementation_sha"] == projection,
                "boundary projection",
            )
    else:
        require(method == "snapshot", "unknown method")
        snapshot(r, sid, folder, projection, plan)
    require(files(folder) == before, "product changed")
    return dict(method=method, files=before, primary=primary, auxiliary=aux)


def snapshot(r, sid, folder, projection, plan):
    for name in plan["files"]:
        raw = r.get(sid, "datasets/" + sid + "/" + name)
        path = folder / name
        if name == "comparison.csv":

            def results(data):
                reader = csv.DictReader(io.StringIO(data.decode()), strict=True)
                return reader.fieldnames, [
                    {k: v for k, v in row.items() if k not in BENCHMARK_FIELDS} for row in reader
                ]

            require(results(raw) == results(path.read_bytes()), name)
            continue
        if not name.endswith(".json"):
            require(raw == path.read_bytes(), name)
            continue
        old, new = load_json(raw), read(path)
        if "implementation_commit" in old:
            old["implementation_commit"] = projection
        if "source_sha256" in old:
            old["source_sha256"] = {k: digest(r.get(sid, k)) for k in plan["sources"]}
        if sid == "phase-2" and name == "metadata.json":
            old.pop("dependency_nodes", None)
            old.pop("invalidation_example", None)
        if sid == "phase-2" and name.startswith("certificates/"):
            old["certificate"]["generation"]["implementation"] = "operations/inference.py"
        compare_results(old, new, name)


def execution(r, sid, folder, projection):
    import re

    prefix = f"datasets/{sid}/"

    def old(k):
        return load_json(r.get(sid, prefix + k))

    actual = read(folder / "execution.json")
    expected = old("execution.json")
    steps = "steps" if sid == "r3-005" else "measurements"

    # Rebind only the declared implementation references, never the plan or input hashes.
    def bind_source(value):
        if isinstance(value, list):
            for child in value:
                bind_source(child)
        elif isinstance(value, dict):
            if "source_sha" in value:
                value["source_sha"] = projection
            for child in value.values():
                bind_source(child)

    bind_source(expected)
    a, b = expected[steps], actual[steps]
    if sid == "r3-001":
        data = b[2]["command"][-1]
        require(Path(data).is_absolute() and data.endswith("/datasets/r3-001"), "workspace")
        a[2]["command"][-1] = a[3]["command"][2] = data
        a[3]["command"][-1] = data + "/independent-verification.json"
        # The remaining time is an argument computed by the running supervisor.
        a[3]["command"][4] = b[3]["command"][4]
        compare_results(actual["calibration"], read(folder / "calibration.json"), "calibration")
        compare_results(
            b[3]["result"], read(folder / "independent-verification.json"), "verification"
        )
    elif sid != "r3-002":
        data = b[1]["command"][-1]
        require(
            Path(data).is_absolute()
            and re.fullmatch("r3" + sid[-1] + "-[a-z0-9_]+/data", "/".join(Path(data).parts[-2:])),
            "worker path",
        )
        a[1]["command"][-1] = a[2]["command"][-1] = data
    compare_results(expected, actual, "execution report")
    return actual


def boundary(r, sid, folder, projection):
    """Pin full R4 metadata and all nested references before arithmetic replay."""

    def baseline(name):
        return load_json(r.get(sid, f"datasets/{sid}/" + name))

    manifest = baseline("manifest.json")
    sources = manifest["binding"]["source_hashes"]
    for key in sources:
        sources[key] = digest(r.get(sid, key))
    h = digest(
        json.dumps(
            manifest["binding"], sort_keys=True, ensure_ascii=False, separators=(",", ":")
        ).encode()
    )
    manifest.update(implementation_sha=projection, input_hash=h)
    for ref in manifest["artifacts"].values():
        raw = (folder / Path(ref["path"]).name).read_bytes()
        ref.update(bytes=len(raw), sha256=digest(raw))
    equal(manifest, read(folder / "manifest.json"), "R4 manifest")
    equal(baseline("solutions.json"), read(folder / "solutions.json"), "solutions")
    for name in ("finite-verification.json", "boundary-overlay.json"):
        old, new = baseline(name), read(folder / name)
        old.update(implementation_sha=projection, input_hash=h, source_hashes=sources)
        if name == "boundary-overlay.json":
            old["finite_evidence"] = old["roots"][1]["evidence"] = manifest["artifacts"]["finite"]
        compare_results(old, new, name)
