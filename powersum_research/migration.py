"""Deterministic inventory of a Git snapshot for the V1-to-V2 migration ledger."""

from __future__ import annotations

import csv
import hashlib
import io
import json
import re
import subprocess
from pathlib import Path, PurePosixPath
from typing import Any

from .strict import EvidenceFormatError, load_json


BASELINE_COMMIT = "7e71cd513602f7ad62f08b4097acfd601d88c39f"
BASELINE_TREE = "0c41ab98e2c42d5dbe231594c34689240341f963"
BASELINE_AUDIT = "https://github.com/oz-coden/power-sum-equations/pull/12#issuecomment-7655342225"
LEDGER_HEADER = (
    "baseline_commit",
    "baseline_tree",
    "path",
    "git_blob",
    "sha256",
    "size_bytes",
    "category",
    "disposition",
    "migration_status",
)


def _git(root: Path, *args: str) -> bytes:
    result = subprocess.run(
        ["git", "-C", str(root), *args],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    return result.stdout


def repository_root(path: Path) -> Path:
    path = path.resolve(strict=True)
    return Path(_git(path, "rev-parse", "--show-toplevel").decode("utf-8").strip()).resolve(strict=True)


def _disposition(path: str) -> tuple[str, str]:
    if path.startswith("datasets/"):
        return "dataset-or-certificate", "歴史的アーカイブとして保持"
    if path.startswith("verification/evidence/"):
        return "audit-evidence", "歴史的アーカイブとして保持"
    if path.startswith("research/"):
        return "study-and-mathematics", "移行"
    if path.startswith("formal/"):
        return "formal-proof", "移行"
    if path.startswith("powersum/"):
        return "mathematical-library", "共通化"
    if path.startswith("experiments/"):
        return "experiment-code", "再実装"
    if path.startswith("verification/"):
        return "validation-code", "分割・統合"
    if path.startswith("analysis/"):
        return "analysis-application", "再配置"
    if path.startswith(".github/"):
        return "ci-automation", "共通化"
    if path.startswith("docs/"):
        return "project-documentation", "移行"
    return "root-metadata-or-policy", "移行"


def build_ledger(root: Path, revision: str = BASELINE_COMMIT) -> tuple[bytes, dict[str, Any]]:
    root = repository_root(root)
    tree = _git(root, "rev-parse", f"{revision}^{{tree}}").decode("ascii").strip()
    if revision == BASELINE_COMMIT and tree != BASELINE_TREE:
        raise EvidenceFormatError(f"baseline tree mismatch: expected {BASELINE_TREE}, got {tree}")
    listing = _git(root, "ls-tree", "-rz", "--full-tree", revision)
    entries: list[tuple[str, str, str]] = []
    for record in listing.split(b"\0"):
        if not record:
            continue
        metadata, raw_path = record.split(b"\t", 1)
        mode, object_type, blob = metadata.decode("ascii").split(" ")
        if object_type != "blob":
            continue
        path = raw_path.decode("utf-8", errors="strict")
        entries.append((path, mode, blob))
    entries.sort(key=lambda item: item[0].encode("utf-8"))

    output = io.StringIO(newline="")
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(LEDGER_HEADER)
    total_bytes = 0
    for path, _mode, blob in entries:
        data = _git(root, "cat-file", "blob", blob)
        category, disposition = _disposition(path)
        total_bytes += len(data)
        writer.writerow(
            (
                revision,
                tree,
                path,
                blob,
                hashlib.sha256(data).hexdigest(),
                len(data),
                category,
                disposition,
                "V1を保全済み・V2への個別移行は未完了",
            )
        )
    ledger = output.getvalue().encode("utf-8")
    metadata = {
        "baseline_commit": revision,
        "baseline_tree": tree,
        "tracked_file_count": len(entries),
        "tracked_bytes": total_bytes,
        "ledger_sha256": hashlib.sha256(ledger).hexdigest(),
    }
    return ledger, metadata


def build_resource_lock(root: Path, directory: str = "datasets") -> bytes:
    """Lock each tracked file under one directory by ID, version, locator and digest."""
    root = repository_root(root)
    prefix = PurePosixPath(directory)
    if prefix.is_absolute() or any(part in ("", ".", "..") for part in prefix.parts):
        raise EvidenceFormatError("resource directory must be a safe repository-relative path")
    tracked = _git(root, "ls-files", "-z", "--", directory).split(b"\0")
    entries: list[dict[str, Any]] = []
    for raw_path in filter(None, tracked):
        path_text = raw_path.decode("utf-8", errors="strict")
        path = root.joinpath(*PurePosixPath(path_text).parts)
        if path.is_symlink() or not path.is_file():
            raise EvidenceFormatError(f"tracked resource is missing or not a regular file: {path_text}")
        relative = PurePosixPath(path_text).as_posix()
        entries.append(
            {
                "resource_id": f"dataset/{relative.removeprefix('datasets/')}",
                "version": "1.0.0",
                "schema_id": "urn:powersum:schema:opaque-artifact:v1",
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                "locator": relative,
                "dependencies": [],
            }
        )
    if not entries:
        raise EvidenceFormatError(f"no tracked resources found under {directory}")
    entries.sort(key=lambda entry: entry["resource_id"])
    from .resources import lock_bytes, load_lock

    payload = lock_bytes(entries)
    load_lock(payload)
    return payload


def verify_snapshot(root: Path, manifest_path: Path) -> dict[str, Any]:
    root = repository_root(root)
    manifest = load_json(manifest_path.read_bytes(), source=str(manifest_path), require_object=True)
    required = {
        "format",
        "format_version",
        "baseline_commit",
        "baseline_tree",
        "audit_reference",
        "tracked_file_count",
        "tracked_bytes",
        "ledger_path",
        "ledger_sha256",
    }
    if set(manifest) != required:
        raise EvidenceFormatError("snapshot manifest fields mismatch")
    if manifest["format"] != "powersum-historical-snapshot" or manifest["format_version"] != 1:
        raise EvidenceFormatError("unsupported historical snapshot manifest")
    if manifest["baseline_commit"] != BASELINE_COMMIT or manifest["baseline_tree"] != BASELINE_TREE:
        raise EvidenceFormatError("historical snapshot does not match the pinned V1 baseline")
    if type(manifest["format_version"]) is not int:
        raise EvidenceFormatError("historical snapshot format version must be an integer")
    if not isinstance(manifest["ledger_path"], str):
        raise EvidenceFormatError("snapshot ledger path must be a string")
    relative_ledger_path = PurePosixPath(manifest["ledger_path"])
    if (
        relative_ledger_path.is_absolute()
        or "\\" in manifest["ledger_path"]
        or any(part in ("", ".", "..") for part in manifest["ledger_path"].split("/"))
    ):
        raise EvidenceFormatError("snapshot ledger path is unsafe")
    ledger_path = root.joinpath(*relative_ledger_path.parts)
    if ledger_path.is_symlink() or root not in ledger_path.resolve(strict=True).parents:
        raise EvidenceFormatError("snapshot ledger path escapes the repository root")
    if not isinstance(manifest["ledger_sha256"], str) or not re.fullmatch(
        r"[0-9a-f]{64}", manifest["ledger_sha256"]
    ):
        raise EvidenceFormatError("snapshot ledger digest is invalid")
    ledger = ledger_path.read_bytes()
    if hashlib.sha256(ledger).hexdigest() != manifest["ledger_sha256"]:
        raise EvidenceFormatError("migration ledger digest mismatch")
    generated, inventory = build_ledger(root, manifest["baseline_commit"])
    if generated != ledger:
        raise EvidenceFormatError("migration ledger content differs from the pinned Git snapshot")
    for key in ("tracked_file_count", "tracked_bytes"):
        if manifest[key] != inventory[key]:
            raise EvidenceFormatError(f"historical snapshot {key} mismatch")
    return inventory


def snapshot_manifest(ledger_path: str, ledger: bytes, metadata: dict[str, Any]) -> bytes:
    document = {
        "format": "powersum-historical-snapshot",
        "format_version": 1,
        **metadata,
        "audit_reference": BASELINE_AUDIT,
        "ledger_path": ledger_path,
        "ledger_sha256": hashlib.sha256(ledger).hexdigest(),
    }
    return (json.dumps(document, ensure_ascii=True, indent=2, sort_keys=True) + "\n").encode("ascii")
