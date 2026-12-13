"""Restore the pinned source objects needed for attribution of corrected results."""

import subprocess
from pathlib import Path

from .core import digest, git, require


def restore_sources(dest: Path, packed: bytes):
    """Restore unreachable amendment sources in the projection, never its parent."""
    import base64
    import gzip

    from .strict import load_json

    require(
        digest(packed) == "c197f85470b5367892aa959d92ec9f9376f02b40c1723ac98b2082486836b144",
        "amendment archive",
    )
    archive = load_json(gzip.decompress(packed), require_object=True)
    require(
        archive["schema_version"] == "r3-001-source-objects-1" and len(archive["objects"]) == 35,
        "source inventory",
    )
    for item in archive["objects"]:
        kind = item["type"]
        require(kind in ("blob", "tree", "commit"), "source type")
        raw = base64.b64decode(item["base64"], validate=True)
        actual = (
            subprocess.check_output(
                ["git", "--no-replace-objects", "hash-object", "-t", kind, "-w", "--stdin"],
                input=raw,
                cwd=dest,
            )
            .decode()
            .strip()
        )
        require(actual == item["sha"], "source object")
    source = archive["execution_source"]
    require(
        git("rev-parse", source + "^{tree}", root=dest).decode().strip()
        == "c162e52d0e4b0e91732a6f9e0d190cc9c3d97063",
        "execution tree",
    )
    git(
        "cat-file",
        "-e",
        "a7fde6b26f062eee208cb0e0a148f018060fe48e:analysis/r4-001-contracts.js",
        root=dest,
    )
    git("fsck", "--full", "--no-reflogs", source, root=dest)
