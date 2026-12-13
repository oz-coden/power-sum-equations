"""Bind saved browser transfers to the exact descriptors consumed by the reader."""

import csv
import gzip
import io
import zipfile
from pathlib import Path

from .archive import digest, require
from .registry import Registry
from .strict import load_json, read_zip_members
from .tables import equal


def zip_floor(members):
    """Necessary byte bound, independent of timestamps and compression level.

    The four nonempty exports are written with DEFLATE. Each local header and
    central entry carries its filename. A nonempty deflate stream takes at
    least 3 bytes, and even a maximal backreference (258 bytes) needs two
    code bits. Extra fields, descriptors and ZIP64 can only raise the bound.
    """
    require(members and all(members.values()), "empty ZIP member")
    return 22 + sum(
        30 + 46 + 2 * len(name.encode("utf-8")) + max(3, (len(raw) + 1031) // 1032)
        for name, raw in members.items()
    )


def original_exports():
    data = Registry().get("r3-005", "verification/evidence/r3-005-inputs/browser-exports.zip")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        names = z.namelist()
    require(len(names) == 4, "export set")
    return read_zip_members(data, expected_members=names)


def descriptor(entry, packed, csv_packed):
    """The actual HTTP reader checks length before decompression and arithmetic."""
    for name in ("compressed_bytes", "bytes", "rows"):
        require(type(entry[name]) is int and entry[name] > 0, "descriptor " + name)
    equal(entry["compressed_bytes"], len(packed), "compressed bytes")
    body = gzip.decompress(packed)
    table = gzip.decompress(csv_packed)
    equal(entry["bytes"], len(body), "uncompressed bytes")
    equal(entry["sha256"], digest(body), "JSONL digest")
    equal(entry["csv_sha256"], digest(table), "CSV digest")
    equal(entry["rows"], len(body.splitlines()), "JSONL rows")
    reader = csv.reader(io.StringIO(table.decode(), newline=""), strict=True)
    equal(next(reader), entry["fields"], "CSV header")
    equal(sum(1 for _ in reader), entry["rows"], "CSV rows")


def response_files(folder, docs):
    """Only the transferred gzip length varies. Keep all other fixture semantics pinned."""

    baseline = Registry().get("r3-001", "datasets/r3-001/manifest.json")

    source = load_json(baseline)
    for name, m in docs.items():
        if not name.endswith("/manifest.json"):
            continue
        parent = Path(name).parent
        refusal = docs[str(parent / "rejection.json")]
        require(refusal["hashes_rebound"] is True, "fixture binding")
        # These are copied from the fixed dataset, not a new measurement.
        for field in ("environment", "generation"):
            equal(m[field], source[field], "fixture " + field)
        entries = m["datasets"] + m["auxiliary_pools"]
        transfers = set()
        for e in entries:
            for k in ("path", "csv"):
                require(Path(e[k]).name == e[k], "transfer filename")
            js = str(parent / e["path"])
            tab = str(parent / e["csv"])
            if js not in docs and tab not in docs:
                continue
            require(js in docs and tab in docs, "transfer pair")
            descriptor(e, (folder / js).read_bytes(), (folder / tab).read_bytes())
            transfers.update((js, tab))
            # Normalize solely after checking physical bytes. A pool also
            # occurs embedded in each referencing table.
            for t in m["datasets"]:
                pool = t.get("image_pool")
                if pool and pool["id"] == e["id"]:
                    equal(pool, e, "embedded pool descriptor")
                    pool["compressed_bytes"] = "<verified>"
            e["compressed_bytes"] = "<verified>"
        require(
            transfers == {p for p in docs if Path(p).parent == parent and p.endswith(".gz")},
            "unbound transfer",
        )
