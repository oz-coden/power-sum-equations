"""A transition ledger describes two immutable endpoints. Live paths may evolve."""

import io
import tarfile
from collections import Counter

from .archive import ROOT, digest, git, require, validate
from .strict import load_jsonl

LANDING = "9ca8308e17a23f49c67d41ab860ea44b47a08f6a"


def ledger(registry):
    original = validate()
    rows = load_jsonl((ROOT / "archive/migration.jsonl").read_bytes())
    require(
        len(rows) == len(original) and {v["old"] for v in rows} == set(original), "ledger coverage"
    )
    with tarfile.open(fileobj=io.BytesIO(git("archive", LANDING))) as tar:
        for row in rows:
            name = row["old"]
            mode, oid, raw = original[name]
            require((row["mode"], row["blob"], row["v1_sha256"]) == (mode, oid, digest(raw)), name)
            data = tar.extractfile(row["destination"]).read()
            require(row["v2_sha256"] == digest(data), name)
            if row["resource"]:
                require(row["resource"] in registry.files, "removed resource " + name)
            if row["method"] == "byte":
                require(raw == data, name)
            require(row["status"] and row["meaning"] and row["method"], name)
    return {
        "assets": len(rows),
        "bytes": sum(map(lambda v: len(v[2]), original.values())),
        "actions": dict(Counter(v["action"] for v in rows)),
    }
