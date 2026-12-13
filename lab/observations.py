"""Compare structured observations with reviewed contracts for frozen studies only."""

import io
import re
import zipfile
from collections import Counter
from datetime import datetime
from pathlib import Path

from .archive import digest, require
from .calibration import contains
from .registry import sha
from .strict import read_zip_members
from .tables import equal, measured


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
            bound = row.pop("artifact_hash_rebound")
            require(
                set(bound) == {"bytes", "sha256"}
                and type(bound["bytes"]) is int
                and bound["bytes"] > 0
                and re.fullmatch("[0-9a-f]{64}", bound["sha256"]),
                "temporary ZIP metadata",
            )
            row["payload"] = digest(data)
        rows.append(row)
    return dict(report, cases=rows)


def signature(log, docs, params):
    return sha(stable({"log": log, "evidence": docs}, params))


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
            contains(seconds, entry["wall_seconds"])


def historical_clocks(doc, seconds):
    """A replay either launches its predecessor or reads an earlier saved report."""
    parts = doc["checks"] if isinstance(doc, dict) else doc
    durations = []
    for part in parts:
        duration = measured(part.get("seconds", part.get("wall_seconds")))
        durations.append(duration)
        if isinstance(part["result"], dict):
            clocks(part["result"], duration)
    contains(seconds, *durations)
    if isinstance(doc, dict) and ("legacy_results" in doc or "legacy" in doc):
        # Only these launchers actually time the predecessor in their first check.
        if parts[0]["command"][-1].endswith(
            ("phase4.json", "phase3.json", "old.json", "--cff-schema")
        ):
            historical_clocks(doc.get("legacy", doc.get("legacy_results")), durations[0])
