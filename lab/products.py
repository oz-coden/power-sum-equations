"""Validate the actual product in a closed schema, both at publication and on collection."""

import csv
import io
import json
import tempfile
from datetime import datetime
from pathlib import Path

from . import calibration
from .archive import digest, require
from .contract import resolve
from .registry import read
from .runner import files, isolated
from .strict import load_json
from .tables import equal, measured, pools


def oracle(plan, out, base, projection, fixed, create, params, permitted):
    folder = out / "product"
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
        equal(plan["expected"], before, "stdout")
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
            report = execution(r, sid, folder, projection, names)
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
            equal(read(out / "00.log"), summary, "execution log")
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
            rows = read(folder / "comparison.json")["rows"]
            reader = csv.DictReader(io.StringIO(raw.decode()))
            buf = io.StringIO()
            w = csv.DictWriter(buf, fieldnames=reader.fieldnames, lineterminator="\n")
            w.writeheader()
            for old, row in zip(reader, rows, strict=True):
                for k in old:
                    if k.endswith("_ns") or k == "peak_traced_python_bytes":
                        old[k] = row[k]
                w.writerow(old)
            require(buf.getvalue().encode() == path.read_bytes(), name)
            continue
        if not name.endswith(".json"):
            require(raw == path.read_bytes(), name)
            continue
        old, new = load_json(raw), read(path)
        if "implementation_commit" in old:
            old["implementation_commit"] = projection
        if "source_sha256" in old:
            old["source_sha256"] = {k: digest(r.get(sid, k)) for k in plan["sources"]}
            stamp = new["executed_at_utc"]
            require(datetime.fromisoformat(stamp).utcoffset().total_seconds() == 0, "UTC")
            old["executed_at_utc"] = stamp
            for key in ("python", "platform", "logical_cpus"):
                if key in old:
                    require(type(new[key]) is type(old[key]) and new[key], key)
                    old[key] = new[key]
        if sid == "phase-2" and name.startswith("certificates/"):
            old["certificate"]["generation"]["implementation"] = "operations/inference.py"
        if name == "comparison.json":

            def number(x):
                require(type(x) is str and str(int(x)) == x and int(x) >= 0, "measurement")
                return x

            old["peak_process_rss_bytes"] = number(new["peak_process_rss_bytes"])
            for group in ("application_order", "rows"):
                for a, b in zip(old[group], new[group], strict=True):
                    for k in a:
                        if k.endswith("_ns") or k in ("nanoseconds", "peak_traced_python_bytes"):
                            a[k] = number(b[k])
        equal(old, new, name)


# Only these scalar observations may vary inside execution reports. In
# particular no scope, count, witness, status, limit or decision is projected out.
OBSERVATIONS = set(
    """wall_seconds max_rss_kib rss_kib seconds maximum_rss_kib joint_wall_seconds
joint_seconds active_wall_seconds projected_main_seconds_with_1_5_margin_plus_signed_reserve
projected_formal_seconds seconds_at_slowest_pilot_rate_for_that_proxy generation_seconds
independent_seconds projected_joint_seconds""".split()
)


def pilot_size(size):
    return type(size) is int and 4 * (10 + 3 + 8) <= size <= 50000000


def execution(r, sid, folder, projection, names):
    import re

    prefix = f"datasets/{sid}/"

    def old(k):
        return load_json(r.get(sid, prefix + k))

    actual = read(folder / "execution.json")
    expected = old("execution.json")
    steps = "steps" if sid == "r3-005" else "measurements"

    def adapt(a, b):
        if type(a) is list:
            for x, y in zip(a, b, strict=True):
                adapt(x, y)
        if type(a) is not dict:
            return
        for k, x in a.items():
            y = b[k]
            if k in OBSERVATIONS:
                a[k] = measured(y)
                if k.endswith("rss_kib"):
                    calibration.worker_rss(y)
            elif k == "saved_data_bytes":
                require(type(y) is int and 0 < y <= 50000000, k)
                a[k] = y
            elif k == "source_sha":
                a[k] = projection
            elif k in ("platform", "python"):
                require(type(y) is str and y, k)
                a[k] = y
            else:
                adapt(x, y)

    adapt(expected, actual)
    a, b = expected[steps], actual[steps]
    if sid == "r3-001":
        data = b[2]["command"][-1]
        require(Path(data).is_absolute() and data.endswith("/datasets/r3-001"), "workspace")
        a[2]["command"][-1] = a[3]["command"][2] = data
        a[3]["command"][-1] = data + "/independent-verification.json"
        remaining = b[3]["command"][4]
        require(type(remaining) is str and 0 < float(remaining) < 60, "remaining time")
        a[3]["command"][4] = remaining
        equal(actual["calibration"], read(folder / "calibration.json"), "calibration")
        equal(b[3]["result"], read(folder / "independent-verification.json"), "verification")
        # The pilot writes a nonempty table and pool, each in JSONL and CSV.
        # At least the gzip headers, deflate blocks and trailers must fit.
        require(pilot_size(b[0]["result"]["generation"]["saved_data_bytes"]), "pilot gzip size")
        calibration.generation(read(folder / "manifest.json"), b[2]["result"]["generation"])
    elif sid == "r3-002":
        calibration.generation(read(folder / "manifest.json"), b[1]["result"])
    else:
        data = b[1]["command"][-1]
        require(
            Path(data).is_absolute()
            and re.fullmatch("r3" + sid[-1] + "-[a-z0-9_]+/data", "/".join(Path(data).parts[-2:])),
            "worker path",
        )
        a[1]["command"][-1] = a[2]["command"][-1] = data
    equal(expected, actual, "execution report")
    calibration.check(sid, actual)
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
        if "environment" in old:
            for key in old["environment"]:
                v = new["environment"][key]
                require(type(v) is str and v, key)
                old["environment"][key] = v
            for path, metrics in old["measurements"].items():
                for k in ("wall_seconds", "cpu_seconds", "peak_python_bytes"):
                    metrics[k] = measured(new["measurements"][path][k])
        else:
            old["finite_evidence"] = old["roots"][1]["evidence"] = manifest["artifacts"]["finite"]
        equal(old, new, name)
