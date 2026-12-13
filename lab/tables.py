"""Closed-world V1 table contracts. Compare metadata by constructing the expected V2 manifest."""

import copy
import json
import math
from datetime import datetime

from .archive import BASE, digest, git, require
from .strict import canonical_json_bytes, load_json

SCHEMAS = {
    "phase-3": "3",
    "phase-4": "4",
    "r3-001": "r3-001-1",
    "r3-002": "r3-002-1",
    **{f"r3-{n:03}": f"r3-{n:03}-data-1" for n in range(3, 6)},
}
POOLS = ("image_pools", "auxiliary_pools")


def equal(a, b, where):
    require(canonical_json_bytes(a) == canonical_json_bytes(b), where)


def measured(v):
    require(type(v) in (int, float) and math.isfinite(v) and v >= 0, "invalid measurement")
    return v


def pools(m):
    return [e for k in POOLS for e in m.get(k, [])]


def source_hashes(r, sid, old):
    return {
        name: digest(r.get(sid, name))
        for k in old
        for name in ["operations/search_runs.py" if k == "powersum/search_runs.py" else k]
    }


def input_digest(r, sid, m):
    v = {"sources": m["source_hashes"]}
    if "specification" in m:
        v["specification"] = m["specification"]
    else:
        raw = r.get(sid, f"research/{sid}/plan.json")
        require(digest(raw) == m["plan_sha256"], "plan")
        v["plan"] = load_json(raw)
    return digest(json.dumps(v, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode())


def verify_sources(r, sid, old, impl):
    import tempfile
    from pathlib import Path

    # The R3-001 amendment is deliberately absent from a normal full clone.
    # Reconstruct its objects in the same isolated projection as the checker.
    with tempfile.TemporaryDirectory() as tmp:
        root = r.root
        if sid == "r3-001":
            root = Path(tmp) / "history"
            r.stage(root, [sid])
        for key, h in old["source_hashes"].items():
            require(digest(git("show", old[impl] + ":" + key, root=root)) == h, key)


def contract(r, sid, old, new, folder, projection):
    from .integrity import unpack

    prefix = f"datasets/{sid}/"
    require(old["schema_version"] == SCHEMAS[sid], "unknown schema")
    equal(
        old,
        load_json(git("show", BASE + ":" + prefix + "manifest.json", root=r.root)),
        "V1 baseline",
    )
    impl = "implementation_sha" if "implementation_sha" in old else "source_sha"
    verify_sources(r, sid, old, impl)
    require(old["input_hash"] == input_digest(r, sid, old), "historic binding")
    expected = copy.deepcopy(old)
    expected[impl] = projection
    expected["source_hashes"] = source_hashes(r, sid, old["source_hashes"])
    expected["input_hash"] = input_digest(r, sid, expected)
    if "created_at_utc" in old:
        stamp = new["created_at_utc"]
        require(datetime.fromisoformat(stamp).utcoffset().total_seconds() == 0, "UTC timestamp")
        expected["created_at_utc"] = stamp
    if "environment" in old:
        for k in old["environment"]:
            v = new["environment"][k]
            require(type(v) is str and (v or k == "cpu"), "environment")
            expected["environment"][k] = v
    for key in ["wall_seconds", "cpu_seconds", "maximum_rss_kib"]:
        if key in old:
            expected[key] = measured(new[key])
    for k in ["research_stage", "generation"]:
        if k in old:
            for field in ("wall_seconds", "max_rss_kib"):
                expected[k][field] = measured(new[k][field])
    sizes = {}

    def table(t):
        a, b = [(folder / t[k]).read_bytes() for k in ["path", "csv"]]
        body = unpack(a)
        t["sha256"] = digest(body)
        for k, v in [
            ("compressed_bytes", len(a)),
            ("bytes", len(body)),
            ("uncompressed_bytes", len(body)),
        ]:
            if k in t:
                t[k] = v
        if "csv_sha256" in t:
            t["csv_sha256"] = digest(unpack(b))
        sizes[t["id"]] = len(a) + len(b)

    aux = pools(expected)
    for t in aux:
        table(t)
    by_id = {x["id"]: x for x in aux}
    for t in expected["datasets"]:
        table(t)
        if t.get("image_pool"):
            t["image_pool"] = by_id[t["image_pool"]["id"]]
    if "output_bytes" in old:
        expected["output_bytes"] = sum(
            sizes[t["id"]] for t in aux + expected["datasets"] if t in aux or t.get("image_pool")
        )
        expected["total_compressed_data_bytes"] = sum(sizes.values())
    if "saved_data_bytes" in old.get("generation", {}):
        expected["generation"]["saved_data_bytes"] = (
            sum(sizes.values())
            + (folder / "calibration.json").stat().st_size
            + len(r.get(sid, prefix + "README.md"))
        )
    equal(
        expected, new, "regeneration manifest: schema, provenance, measurements or scientific scope"
    )
    return sum(a["rows"] for a in aux)
