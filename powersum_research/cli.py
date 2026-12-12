"""Command-line tools for reproducible research resources and migration records."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Sequence

from .migration import (
    BASELINE_COMMIT,
    build_ledger,
    build_resource_lock,
    repository_root,
    snapshot_manifest,
    verify_snapshot,
)
from .resources import ResourceResolver
from .studies import validate_study_file


def _default_root() -> Path:
    return Path(__file__).resolve().parents[1]


def _output_path(path: Path, root: Path, *, root_parent: bool = False) -> Path:
    root = root.resolve(strict=True)
    output = path.resolve(strict=False)
    if path.is_symlink() or root not in output.parents:
        raise ValueError(f"output must be a non-symlink path below the repository root: {path}")
    if root_parent and output.parent != root:
        raise ValueError(f"this lock format requires its output in the repository root: {path}")
    return output


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    verify = subparsers.add_parser("verify-lock", help="verify resource digests from any working directory")
    verify.add_argument("--lock", type=Path, default=_default_root() / "resources.lock.json")
    verify.add_argument("--max-resource-bytes", type=int, default=1024 * 1024 * 1024)

    build_lock = subparsers.add_parser("build-lock", help="build a content lock for tracked files")
    build_lock.add_argument("--root", type=Path, default=_default_root())
    build_lock.add_argument("--directory", default="datasets")
    build_lock.add_argument("--output", type=Path, default=_default_root() / "resources.lock.json")

    inventory = subparsers.add_parser("build-ledger", help="inventory a Git revision into CSV")
    inventory.add_argument("--root", type=Path, default=_default_root())
    inventory.add_argument("--revision", default=BASELINE_COMMIT)
    inventory.add_argument(
        "--output", type=Path, default=_default_root() / "docs" / "v2-migration-ledger.csv"
    )
    inventory.add_argument(
        "--manifest-output", type=Path, default=_default_root() / "archives" / "v1-snapshot.json"
    )

    snapshot = subparsers.add_parser("verify-snapshot", help="verify the retained V1 snapshot and ledger")
    snapshot.add_argument("--root", type=Path, default=_default_root())
    snapshot.add_argument(
        "--manifest", type=Path, default=_default_root() / "archives" / "v1-snapshot.json"
    )

    study = subparsers.add_parser("verify-study", help="validate a study and its locked resource references")
    study.add_argument("--manifest", type=Path, required=True)
    study.add_argument("--lock", type=Path, default=_default_root() / "resources.lock.json")

    args = parser.parse_args(argv)
    if args.command == "verify-lock":
        result = ResourceResolver(args.lock, max_resource_bytes=args.max_resource_bytes).verify_all()
        print(json.dumps(result, sort_keys=True))
    elif args.command == "build-lock":
        root = repository_root(args.root)
        output = _output_path(args.output, root, root_parent=True)
        payload = build_resource_lock(root, args.directory)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(payload)
        print(json.dumps({"output": str(output), "sha256": hashlib.sha256(payload).hexdigest()}))
    elif args.command == "build-ledger":
        if args.revision != BASELINE_COMMIT:
            raise ValueError("this snapshot command only supports the pinned V1 baseline")
        ledger, metadata = build_ledger(args.root, args.revision)
        root = repository_root(args.root)
        output = _output_path(args.output, root)
        manifest_output = _output_path(args.manifest_output, root)
        if output == manifest_output:
            raise ValueError("ledger and snapshot manifest must use different output paths")
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(ledger)
        manifest = snapshot_manifest(output.relative_to(root).as_posix(), ledger, metadata)
        manifest_output.parent.mkdir(parents=True, exist_ok=True)
        manifest_output.write_bytes(manifest)
        print(json.dumps(metadata, sort_keys=True))
    elif args.command == "verify-study":
        resolver = ResourceResolver(args.lock)
        result = validate_study_file(args.manifest, resolver.lock)
        print(
            json.dumps(
                {"study_id": result.study_id, "version": result.version, "claims": result.claim_count},
                sort_keys=True,
            )
        )
    else:
        print(json.dumps(verify_snapshot(args.root, args.manifest), sort_keys=True))


if __name__ == "__main__":
    main()
