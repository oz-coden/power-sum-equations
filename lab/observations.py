"""Compare structured observations with reviewed contracts for frozen studies only."""

import io
import re
import zipfile
from collections import Counter
from datetime import datetime
from pathlib import Path

from .archive import digest, require
from .calibration import contains, worker_rss
from .registry import sha
from .strict import read_zip_members
from .tables import equal, measured
from .transfers import original_exports, zip_floor


def runtime(key, value):
    require(type(value) is str and value.strip() and value.isprintable(), key)
    if key == "python":
        require(re.fullmatch(r"\d+\.\d+\.\d+\S*", value), key)


def stable(value, params, key=""):
    """Retain schema, types, array order, verdicts, subjects and all nonvolatile values."""
    if isinstance(value, dict):
        return {k: stable(v, params, k) for k, v in value.items()}
    if isinstance(value, list):
        return [stable(v, params, key) for v in value]
    if key in {"seconds", "wall_seconds", "elapsed_seconds", "checkpoint_seconds", "cpu_seconds"}:
        measured(value)
        return None
    if key in {
        "maximum_rss_kib",
        "max_rss_kib",
        "rss_kib",
        "js_heap_used_bytes",
        "peak_python_bytes",
    }:
        require(type(value) is int and value >= 0, key)
        return None
    if key in {"python", "platform"}:
        runtime(key, value)
        return None
    if key in {"created_at", "executed_at_utc"}:
        require(datetime.fromisoformat(value).tzinfo is not None, "timestamp")
        return None
    if key == "unittest_output":
        return re.sub(r"(?m)^(Ran \d+ tests? in )\d+\.\d+s$", r"\1<duration>s", value)
    if key == "command" and Path(value).is_absolute():
        if value == params["cff"]:
            return ["cff"]
        name = Path(value).name
        require(
            name in {"phase4.json", "phase3.json", "old.json", "restart.json"}, "historical path"
        )
        return ["temporary", name]
    return value


def fixtures(report, path):
    """Check each retained fixture and reconstruct the census, not just its total."""
    cases = report["cases"]
    inputs = path.name == "rebound.zip"
    if inputs:
        names = [c["case"] + ".zip" for c in cases]
        counts = dict(Counter(c["group"] for c in cases))
        equal(counts, {"audit40": 40, "new": 92}, "R3-005 raw-input plan")
        equal(counts, report["counts"], "case totals")
        equal(dict(Counter(c["rejected_at"] for c in cases)), report["layers"], "rejection layers")
    else:
        exports = original_exports()
        names = [f"{c['P']}/{c['kind']}/{c['filename']}" for c in cases]
        equal(report["rebound_rejections"], len(cases), "M01 total")
        require(len(cases) == 58, "R3-005 M01 plan")
    payloads = read_zip_members(path.read_bytes(), expected_members=names)
    rows = []
    for c, name in zip(cases, names, strict=True):
        data = payloads[name]
        row = dict(c)
        if inputs:
            require(c["expected"] == c["rejected_at"], "wrong rejection")
            equal(
                row.pop("artifact"), dict(bytes=len(data), sha256=digest(data)), "rebound artifact"
            )
            # Deliberately invalid inner ZIPs can have duplicated or relative names.
            # Compare the ordered members, including duplicates, without extracting.
            require(
                len(data) < 1000000 and data.endswith(b"\0\0") and data[-22:-18] == b"PK\x05\x06",
                "case envelope",
            )
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                members = z.infolist()
                require(sum(m.file_size for m in members) < 1000000, "case size")
                row["payload"] = [[m.orig_filename, digest(z.read(m))] for m in members]
        else:
            require(c["accepted"] is False and c["semantic_rejection"] is True, "M01 verdict")
            # V1 retained the changed member, not the timestamped temporary archive.
            filename = c["filename"]
            require(filename in exports and data != exports[filename], "unchanged fixture")
            minimum = zip_floor(exports | {filename: data})
            bound = row.pop("artifact_hash_rebound")
            require(
                type(bound) is dict
                and set(bound) == {"bytes", "sha256"}
                and type(bound["bytes"]) is int
                and minimum <= bound["bytes"] < 2**64
                and type(bound["sha256"]) is str
                and re.fullmatch("[0-9a-f]{64}", bound["sha256"]),
                "temporary ZIP metadata",
            )
            row["payload"] = digest(data)
        rows.append(row)
    return dict(report, cases=rows)


def signature(log, docs, params):
    return sha(stable({"log": log, "evidence": docs}, params))


def restart_clocks(doc, seconds):
    durations = []
    for row in doc["observations"]:
        contains(row["elapsed_seconds"], row["checkpoint_seconds"])
        durations.append(row["elapsed_seconds"])
    contains(seconds, *durations)


def test_duration(text, seconds):
    # unittest reports a decimal duration rounded for display.
    matches = re.findall(r"(?m)^Ran \d+ tests? in (\d+\.\d+)s$", text)
    require(len(matches) == 1, "test duration")
    precision = len(matches[0].split(".")[1])
    contains(seconds + 0.5 * 10**-precision, float(matches[0]))


def checker_limits(command, result):
    # Apply bounds only to the timed checker, never to its surrounding launcher.
    for k in ("maximum_rss_kib", "max_rss_kib", "rss_kib"):
        if k in result:
            worker_rss(result[k])
    if "wall_seconds" in result:
        limits = {
            "r3_001_checker": 60,
            "r3_002_checker": 60,
            "phase4_residue_checker": 180,
            "phase4_research_checker": 180,
            "recurrence_supplement4": 90,
        }
        for name, cap in limits.items():
            if any(word.removesuffix(".py").endswith(name) for word in command):
                require(measured(result["wall_seconds"]) <= cap, "checker time limit")


def clocks(log, seconds):
    for key in ("wall_seconds", "seconds", "joint_seconds", "joint_wall_seconds"):
        if key in log:
            contains(seconds, log[key])
    if "stage" in log and isinstance(log["stage"], dict):
        contains(seconds, log["stage"]["wall_seconds"])
    if "measurements" in log and isinstance(log["measurements"], dict):
        for entry in log["measurements"].values():
            require(
                measured(entry["wall_seconds"]) <= measured(entry["seconds_cap"]), "worker limit"
            )
        contains(seconds, *(entry["wall_seconds"] for entry in log["measurements"].values()))


def historical_clocks(doc, seconds, environment=None):
    """A replay either launches its predecessor or reads an earlier saved report."""
    parts = doc["checks"] if isinstance(doc, dict) else doc
    if isinstance(doc, dict):
        env = doc.get("environment", doc)
        if "python" in env:
            current = {k: env[k] for k in ("python", "platform")}
            if environment is not None:
                equal(current, environment, "nested runtime")
            environment = current
    durations = []
    for part in parts:
        duration = measured(part.get("seconds", part.get("wall_seconds")))
        durations.append(duration)
        if isinstance(part["result"], dict):
            result = part["result"]
            clocks(result, duration)
            checker_limits(part["command"], result)
            if "unittest_output" in result:
                test_duration(result["unittest_output"], duration)
            if "experiments/phase3_restart_demo.py" in part["command"]:
                restart_clocks(doc["restart_demo"], duration)
    contains(seconds, *durations)
    if isinstance(doc, dict) and ("legacy_results" in doc or "legacy" in doc):
        # Only these launchers actually time the predecessor in their first check.
        if parts[0]["command"][-1].endswith(
            ("phase4.json", "phase3.json", "old.json", "--cff-schema")
        ):
            historical_clocks(
                doc.get("legacy", doc.get("legacy_results")), durations[0], environment
            )


def cpu_times(step, *intervals):
    # wait4 exposes user and system CPU independently at microsecond precision.
    # Allow rounding on their sum only. The absolute CPU cap stays exact.
    contains(measured(step["cpu"]) + 2e-6, *intervals)


def peak_rss(step, value):
    require(type(value) is int and 0 <= value <= step["rss_bytes"], "process RSS")


def process_metrics(log, step):
    """Compare Linux process peaks and CPU with the supervising process record."""
    for key in ("maximum_rss_kib", "max_rss_kib", "rss_kib"):
        if key in log:
            value = log[key]
            require(type(value) is int, "RSS unit")
            peak_rss(step, value * 1024)
    if "cpu_seconds" in log:
        cpu_times(step, log["cpu_seconds"])
    if "stage" in log and isinstance(log["stage"], dict):
        process_metrics(log["stage"], step)
    if isinstance(log.get("measurements"), dict):
        cpu_times(step, *(x["cpu_seconds"] for x in log["measurements"].values()))


def comparison_clocks(doc, seconds, step=None):
    # Phase 1 times each case serially. cpu_ns overlaps the wall intervals.
    require(type(doc["logical_cpus"]) is int and doc["logical_cpus"] > 0, "logical CPUs")
    if step is not None:
        peak_rss(step, int(doc["peak_process_rss_bytes"]))
        cpu_times(step, sum(int(row["cpu_ns"]) for row in doc["rows"]) / 1e9)
    ns = sum(int(r["nanoseconds"]) for r in doc["application_order"])
    for row in doc["rows"]:
        ns += sum(
            int(row[k])
            for k in (
                "generation_ns",
                "certificate_check_ns",
                "baseline_exact_search_ns",
                "filter_and_exact_checks_ns",
            )
        )
    contains(seconds, ns / 1e9)


def table_clocks(folder, sid, seconds, step=None):
    """Reconcile only the timing-bearing tables, using fixed file names."""
    import csv
    import math

    from .integrity import unpack
    from .strict import load_json, load_jsonl

    elapsed = []
    cpu = []
    conditions = {}
    names = {
        "phase-3": ("search-results", "algorithm-performance", "forward-inverse", "forward-cost"),
        "phase-4": ("cost-validation", "inverse-validation", "easy-controls"),
    }
    for name in names[sid]:
        raw = unpack((folder / (name + ".csv.gz")).read_bytes()).decode()
        records = load_jsonl(unpack((folder / (name + ".jsonl.gz")).read_bytes()))
        reader = csv.DictReader(io.StringIO(raw, newline=""))
        fields = [k for k in reader.fieldnames if k.endswith("_seconds") or k == "result"]
        for row, line in zip(records, reader, strict=True):
            for k in fields:
                if k in row:
                    equal(load_json(line[k]), row[k], "CSV clock " + k)
            if "cpu_seconds" in row:
                cpu.append(measured(row["cpu_seconds"]) * (100 if name == "forward-cost" else 1))
            if "phases_seconds" in row:
                contains(
                    row.get("search_seconds", row["total_seconds"]), *row["phases_seconds"].values()
                )
            if "search_seconds" in row:
                parts = {
                    k: measured(row[k])
                    for k in fields
                    if k not in {"total_seconds", "phases_seconds"}
                }
                require(
                    abs(math.fsum(parts.values()) - row["total_seconds"]) <= 1e-9, "benchmark sum"
                )
                if sid == "phase-4":
                    # Twelve algorithm/repeat rows refer to ONE condition run per subject.
                    pair = [
                        parts.pop(k)
                        for k in ("condition_generation_seconds", "condition_check_seconds")
                    ]
                    equal(
                        conditions.setdefault(sha(row["subject"]), pair),
                        pair,
                        "shared condition clocks",
                    )
                elapsed.extend(parts.values())
            elif "result" in row:
                inner = row["result"]
                cpu.append(measured(inner["cpu_seconds"]))
                equal(row["inverse_seconds"], inner["total_seconds"], "inverse clock")
                contains(inner["total_seconds"], *inner["phases_seconds"].values())
                elapsed.append(row["inverse_seconds"])
            else:
                elapsed.extend(
                    row[k]
                    for k in ("total_seconds", "inverse_seconds", "greedy_seconds", "root_seconds")
                    if k in row
                )
            if "forward_seconds" in row:
                elapsed.append(100 * row["forward_seconds"])
    for pair in conditions.values():
        elapsed.extend(pair)
    contains(seconds, math.fsum(elapsed))
    if step is not None:
        cpu_times(step, math.fsum(cpu))
