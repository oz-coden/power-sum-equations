"""Content-addressed resource locks and location-independent resolution."""

from __future__ import annotations

import hashlib
import json
import re
import stat
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Any

from .strict import EvidenceFormatError, canonical_json_bytes, load_json


_RESOURCE_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._/-]*\Z")
_VERSION = re.compile(r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\Z")
_DIGEST = re.compile(r"[0-9a-f]{64}\Z")
_LOCK_FORMAT = "powersum-resource-lock"
_LOCK_VERSION = 1


@dataclass(frozen=True)
class Dependency:
    resource_id: str
    version: str
    sha256: str


@dataclass(frozen=True)
class Resource:
    resource_id: str
    version: str
    schema_id: str
    sha256: str
    locator: str
    dependencies: tuple[Dependency, ...]


@dataclass(frozen=True)
class ResourceLock:
    resources: tuple[Resource, ...]


def _expect_keys(value: dict[str, Any], expected: set[str], context: str) -> None:
    actual = set(value)
    if actual != expected:
        raise EvidenceFormatError(
            f"{context}: fields mismatch (missing={sorted(expected - actual)}, unknown={sorted(actual - expected)})"
        )


def _identifier(value: Any, pattern: re.Pattern[str], field: str) -> str:
    if not isinstance(value, str) or not pattern.fullmatch(value):
        raise EvidenceFormatError(f"{field}: invalid identifier")
    return value


def _locator(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value or "\\" in value or "\x00" in value:
        raise EvidenceFormatError(f"{field}: invalid relative POSIX locator")
    if any(part in ("", ".", "..") for part in value.split("/")):
        raise EvidenceFormatError(f"{field}: locator must use normalized path components")
    path = PurePosixPath(value)
    if path.is_absolute() or any(part in ("", ".", "..") for part in path.parts):
        raise EvidenceFormatError(f"{field}: locator must stay below the lockfile directory")
    return value


def load_lock(payload: bytes | str) -> ResourceLock:
    document = load_json(payload, source="resource lock", require_object=True)
    _expect_keys(document, {"format", "format_version", "resources"}, "resource lock")
    if document["format"] != _LOCK_FORMAT or type(document["format_version"]) is not int:
        raise EvidenceFormatError("resource lock: unsupported format")
    if document["format_version"] != _LOCK_VERSION:
        raise EvidenceFormatError("resource lock: unsupported version")
    entries = document["resources"]
    if not isinstance(entries, list) or not entries or len(entries) > 100_000:
        raise EvidenceFormatError("resource lock: resources must be a non-empty bounded list")

    resources: list[Resource] = []
    identities: set[tuple[str, str]] = set()
    for index, entry in enumerate(entries):
        context = f"resource lock.resources[{index}]"
        if not isinstance(entry, dict):
            raise EvidenceFormatError(f"{context}: expected object")
        _expect_keys(
            entry,
            {"resource_id", "version", "schema_id", "sha256", "locator", "dependencies"},
            context,
        )
        resource_id = _identifier(entry["resource_id"], _RESOURCE_ID, f"{context}.resource_id")
        version = _identifier(entry["version"], _VERSION, f"{context}.version")
        schema_id = entry["schema_id"]
        if not isinstance(schema_id, str) or not schema_id or any(ord(char) < 0x20 for char in schema_id):
            raise EvidenceFormatError(f"{context}.schema_id: invalid schema identifier")
        digest = _identifier(entry["sha256"], _DIGEST, f"{context}.sha256")
        locator = _locator(entry["locator"], f"{context}.locator")
        key = (resource_id, version)
        if key in identities:
            raise EvidenceFormatError(f"{context}: duplicate resource identity {key!r}")
        identities.add(key)

        raw_dependencies = entry["dependencies"]
        if not isinstance(raw_dependencies, list):
            raise EvidenceFormatError(f"{context}.dependencies: expected list")
        dependencies: list[Dependency] = []
        seen_dependencies: set[tuple[str, str]] = set()
        for dep_index, dependency in enumerate(raw_dependencies):
            dep_context = f"{context}.dependencies[{dep_index}]"
            if not isinstance(dependency, dict):
                raise EvidenceFormatError(f"{dep_context}: expected object")
            _expect_keys(dependency, {"resource_id", "version", "sha256"}, dep_context)
            dep_id = _identifier(dependency["resource_id"], _RESOURCE_ID, f"{dep_context}.resource_id")
            dep_version = _identifier(dependency["version"], _VERSION, f"{dep_context}.version")
            dep_hash = _identifier(dependency["sha256"], _DIGEST, f"{dep_context}.sha256")
            dep_key = (dep_id, dep_version)
            if dep_key in seen_dependencies or dep_key == key:
                raise EvidenceFormatError(f"{dep_context}: duplicate or self dependency")
            seen_dependencies.add(dep_key)
            dependencies.append(Dependency(dep_id, dep_version, dep_hash))
        resources.append(Resource(resource_id, version, schema_id, digest, locator, tuple(dependencies)))

    by_identity = {(item.resource_id, item.version): item for item in resources}
    for item in resources:
        for dependency in item.dependencies:
            target = by_identity.get((dependency.resource_id, dependency.version))
            if target is None:
                raise EvidenceFormatError(
                    f"{item.resource_id}: missing locked dependency {dependency.resource_id}@{dependency.version}"
                )
            if target.sha256 != dependency.sha256:
                raise EvidenceFormatError(
                    f"{item.resource_id}: dependency digest mismatch for {dependency.resource_id}"
                )
    _reject_cycles(by_identity)
    return ResourceLock(tuple(resources))


def _reject_cycles(resources: dict[tuple[str, str], Resource]) -> None:
    remaining = {
        identity: len(resource.dependencies) for identity, resource in resources.items()
    }
    dependents: dict[tuple[str, str], list[tuple[str, str]]] = {
        identity: [] for identity in resources
    }
    for identity, resource in resources.items():
        for dependency in resource.dependencies:
            dependents[(dependency.resource_id, dependency.version)].append(identity)

    ready = [identity for identity, count in remaining.items() if count == 0]
    processed = 0
    while ready:
        identity = ready.pop()
        processed += 1
        for dependent in dependents[identity]:
            remaining[dependent] -= 1
            if remaining[dependent] == 0:
                ready.append(dependent)
    if processed != len(resources):
        cycle_node = next(identity for identity, count in remaining.items() if count > 0)
        raise EvidenceFormatError(f"resource dependency cycle at {cycle_node[0]}@{cycle_node[1]}")


def lock_bytes(resources: list[dict[str, Any]]) -> bytes:
    """Serialize a lock document deterministically before it is parsed or committed."""
    return canonical_json_bytes(
        {"format": _LOCK_FORMAT, "format_version": _LOCK_VERSION, "resources": resources}
    )


class ResourceResolver:
    """Resolve and verify locked resources relative to the lockfile, not cwd."""

    def __init__(self, lock_path: Path, *, max_resource_bytes: int = 1024 * 1024 * 1024):
        if type(max_resource_bytes) is not int or max_resource_bytes < 0:
            raise ValueError("max_resource_bytes must be a nonnegative integer")
        self.lock_path = lock_path.resolve(strict=True)
        self.root = self.lock_path.parent.resolve(strict=True)
        self.max_resource_bytes = max_resource_bytes
        lock_size = self.lock_path.stat().st_size
        if lock_size > 16 * 1024 * 1024:
            raise EvidenceFormatError("resource lock exceeds 16 MiB limit")
        self.lock = load_lock(self.lock_path.read_bytes())
        self._resources = {
            (resource.resource_id, resource.version): resource for resource in self.lock.resources
        }

    def _path_for(self, resource: Resource) -> Path:
        candidate = self.root.joinpath(*PurePosixPath(resource.locator).parts)
        path = candidate.resolve(strict=True)
        if self.root not in path.parents or candidate.is_symlink():
            raise EvidenceFormatError(f"{resource.resource_id}: locator escapes lockfile root or is a symlink")
        for parent in candidate.parents:
            if parent == self.root:
                break
            if parent.is_symlink():
                raise EvidenceFormatError(f"{resource.resource_id}: symlink in resource locator")
        if not stat.S_ISREG(path.stat().st_mode):
            raise EvidenceFormatError(f"{resource.resource_id}: resource is not a regular file")
        return path

    def resolve(self, resource_id: str, version: str) -> Path:
        resource = self._resources.get((resource_id, version))
        if resource is None:
            raise EvidenceFormatError(f"resource is not present in the lock: {resource_id}@{version}")
        path = self._path_for(resource)
        if path.stat().st_size > self.max_resource_bytes:
            raise EvidenceFormatError(f"{resource_id}: resource size limit exceeded")
        digest = hashlib.sha256()
        size = 0
        with path.open("rb") as stream:
            while chunk := stream.read(1024 * 1024):
                size += len(chunk)
                if size > self.max_resource_bytes:
                    raise EvidenceFormatError(f"{resource_id}: resource size limit exceeded")
                digest.update(chunk)
        if digest.hexdigest() != resource.sha256:
            raise EvidenceFormatError(f"{resource_id}: content digest mismatch")
        return path

    def read_bytes(self, resource_id: str, version: str) -> bytes:
        """Return the exact verified bytes so callers do not reopen a checked path."""
        resource = self._resources.get((resource_id, version))
        if resource is None:
            raise EvidenceFormatError(f"resource is not present in the lock: {resource_id}@{version}")
        path = self._path_for(resource)
        if path.stat().st_size > self.max_resource_bytes:
            raise EvidenceFormatError(f"{resource_id}: resource size limit exceeded")
        digest = hashlib.sha256()
        content = bytearray()
        with path.open("rb") as stream:
            while chunk := stream.read(1024 * 1024):
                content.extend(chunk)
                if len(content) > self.max_resource_bytes:
                    raise EvidenceFormatError(f"{resource_id}: resource size limit exceeded")
                digest.update(chunk)
        if digest.hexdigest() != resource.sha256:
            raise EvidenceFormatError(f"{resource_id}: content digest mismatch")
        return bytes(content)

    def verify_all(self) -> dict[str, int]:
        total_bytes = 0
        for resource in self.lock.resources:
            path = self.resolve(resource.resource_id, resource.version)
            total_bytes += path.stat().st_size
        return {"resources": len(self.lock.resources), "bytes": total_bytes}
