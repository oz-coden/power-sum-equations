"""Inputs shared by study registration, execution and verification."""

import hashlib
import math
import subprocess
from pathlib import Path

from .strict import canonical_json_bytes

ROOT = Path(__file__).resolve().parents[1]
BASE = "7e71cd513602f7ad62f08b4097acfd601d88c39f"

SERIES = [
    *(f"phase-{i}" for i in range(6)),
    "r4-001",
    *(f"r3-{i:03}" for i in range(1, 6)),
]


def git(*args, root=ROOT):
    return subprocess.check_output(["git", "--no-replace-objects", *args], cwd=root)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def equal(a, b, where):
    require(canonical_json_bytes(a) == canonical_json_bytes(b), where)


def measured(v):
    require(type(v) in (int, float) and math.isfinite(v) and v >= 0, "invalid measurement")
    return v


def unpack(raw):
    import gzip
    import io

    with gzip.open(io.BytesIO(raw), "rb") as f:
        data = f.read(128 * 1024**2 + 1)
    require(len(data) <= 128 * 1024**2, "gzip budget")
    return data
