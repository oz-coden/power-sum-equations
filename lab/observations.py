"""Compare structured observations with reviewed contracts for frozen studies only."""

import io
import re
import zipfile
from collections import Counter

from .core import digest, equal, require
from .registry import sha
from .strict import read_zip_members
from .transfers import original_exports

# Only registered series use these projections. User-defined oracle products
# always compare in full. Unknown keys (including limits and decisions) survive.
LOG_FIELDS = frozenset(
    """
    seconds wall_seconds elapsed_seconds checkpoint_seconds cpu_seconds
    maximum_rss_kib max_rss_kib rss_kib js_heap_used_bytes peak_python_bytes
    python platform created_at executed_at_utc
""".split()
)
BENCHMARK_FIELDS = frozenset(
    """
    cpu_seconds phases_seconds total_seconds checkpoint_seconds
    condition_certificate_check_seconds condition_certificate_generation_seconds
    independent_replay_seconds save_seconds search_seconds serialization_seconds
    forward_seconds inverse_seconds condition_check_seconds condition_generation_seconds
    verification_seconds greedy_seconds root_seconds peak_python_bytes
    cpu_ns generation_ns certificate_check_ns baseline_exact_search_ns
    filter_and_exact_checks_ns nanoseconds peak_traced_python_bytes
""".split()
)
REPORT_FIELDS = (
    LOG_FIELDS
    | BENCHMARK_FIELDS
    | frozenset(
        """
    created_at_utc logical_cpus peak_process_rss_bytes environment
    joint_wall_seconds joint_seconds active_wall_seconds generation_seconds
    independent_seconds projected_formal_seconds projected_joint_seconds
    projected_main_seconds_with_1_5_margin_plus_signed_reserve
    seconds_at_slowest_pilot_rate_for_that_proxy saved_data_bytes
""".split()
    )
)


def stable(value, fields=LOG_FIELDS):
    """Keep required keys and sequence order, leaving recorded values untouched on disk."""
    if isinstance(value, dict):
        result = {}
        for key, item in value.items():
            if key in {"limits", "specification"}:
                result[key] = item
            else:
                result[key] = None if key in fields else stable(item, fields)
        return result
    if isinstance(value, list):
        return [stable(v, fields) for v in value]
    return value


def compare_results(expected, actual, label):
    equal(stable(expected, REPORT_FIELDS), stable(actual, REPORT_FIELDS), label)


EXPORT_LIMIT = 64 * 1024**2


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
            # The checker retained the changed member, not the timestamped temporary archive.
            filename = c["filename"]
            require(filename in exports and data != exports[filename], "unchanged fixture")
            # A semantic rejection requires passing the actual ZIP reader first.
            # The temporary archive is gone. Its length is a report, not a proof.
            bound = row.pop("artifact_hash_rebound")
            require(
                type(bound) is dict
                and set(bound) == {"bytes", "sha256"}
                and type(bound["bytes"]) is int
                and 0 < bound["bytes"] <= EXPORT_LIMIT
                and type(bound["sha256"]) is str
                and re.fullmatch("[0-9a-f]{64}", bound["sha256"]),
                "temporary ZIP metadata",
            )
            row["payload"] = digest(data)
        rows.append(row)
    return dict(report, cases=rows)


def signature(log, docs):
    return sha(stable({"log": log, "evidence": docs}))
