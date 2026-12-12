"""Versioned study-manifest validation against an exact resource lock."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .resources import ResourceLock, _expect_keys
from .strict import EvidenceFormatError, load_json


_STUDY_ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
_VERSION = re.compile(r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\Z")
_CLAIM_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*\Z")
_DIGEST = re.compile(r"[0-9a-f]{64}\Z")
_STUDY_FORMAT = "powersum-study"
_STUDY_VERSION = 1


@dataclass(frozen=True)
class StudyManifest:
    study_id: str
    version: str
    title: str
    status: str
    resources: tuple[tuple[str, str, str], ...]
    claim_count: int


def validate_study(payload: bytes | str, resource_lock: ResourceLock) -> StudyManifest:
    document = load_json(payload, source="study manifest", require_object=True)
    _expect_keys(
        document,
        {"format", "format_version", "study_id", "version", "title", "status", "scope", "resources", "claims"},
        "study manifest",
    )
    if document["format"] != _STUDY_FORMAT or type(document["format_version"]) is not int:
        raise EvidenceFormatError("study manifest: unsupported format")
    if document["format_version"] != _STUDY_VERSION:
        raise EvidenceFormatError("study manifest: unsupported version")
    study_id = document["study_id"]
    if not isinstance(study_id, str) or not _STUDY_ID.fullmatch(study_id):
        raise EvidenceFormatError("study manifest.study_id: invalid identifier")
    version = document["version"]
    if not isinstance(version, str) or not _VERSION.fullmatch(version):
        raise EvidenceFormatError("study manifest.version: invalid version")
    title = document["title"]
    if not isinstance(title, str) or not title.strip():
        raise EvidenceFormatError("study manifest.title: expected non-empty string")
    status = document["status"]
    if not isinstance(status, str) or status not in {"exploratory", "formal", "archived"}:
        raise EvidenceFormatError("study manifest.status: unsupported lifecycle status")
    if not isinstance(document["scope"], dict) or not document["scope"]:
        raise EvidenceFormatError("study manifest.scope: expected a non-empty object")

    locked = {
        (resource.resource_id, resource.version): resource for resource in resource_lock.resources
    }
    resources_value = document["resources"]
    if not isinstance(resources_value, list):
        raise EvidenceFormatError("study manifest.resources: expected list")
    resources: list[tuple[str, str, str]] = []
    seen_resources: set[tuple[str, str]] = set()
    seen_resource_ids: set[str] = set()
    for index, item in enumerate(resources_value):
        context = f"study manifest.resources[{index}]"
        if not isinstance(item, dict):
            raise EvidenceFormatError(f"{context}: expected object")
        _expect_keys(item, {"resource_id", "version", "sha256"}, context)
        resource_id, resource_version, digest = item["resource_id"], item["version"], item["sha256"]
        if not all(isinstance(value, str) for value in (resource_id, resource_version, digest)):
            raise EvidenceFormatError(f"{context}: resource identity fields must be strings")
        if not _DIGEST.fullmatch(digest):
            raise EvidenceFormatError(f"{context}.sha256: invalid digest")
        identity = (resource_id, resource_version)
        if identity in seen_resources or resource_id in seen_resource_ids:
            raise EvidenceFormatError(f"{context}: duplicate resource identity")
        seen_resources.add(identity)
        seen_resource_ids.add(resource_id)
        locked_resource = locked.get(identity)
        if locked_resource is None or locked_resource.sha256 != digest:
            raise EvidenceFormatError(f"{context}: resource is not pinned by the supplied lock")
        resources.append((resource_id, resource_version, digest))

    claims = document["claims"]
    if not isinstance(claims, list) or not claims:
        raise EvidenceFormatError("study manifest.claims: expected a non-empty list")
    claim_ids: set[str] = set()
    for index, claim in enumerate(claims):
        context = f"study manifest.claims[{index}]"
        if not isinstance(claim, dict):
            raise EvidenceFormatError(f"{context}: expected object")
        _expect_keys(
            claim,
            {"claim_id", "title", "statement", "status", "assumptions", "resources"},
            context,
        )
        claim_id = claim["claim_id"]
        if not isinstance(claim_id, str) or not _CLAIM_ID.fullmatch(claim_id) or claim_id in claim_ids:
            raise EvidenceFormatError(f"{context}.claim_id: invalid or duplicate claim identifier")
        claim_ids.add(claim_id)
        for field in ("title", "statement"):
            if not isinstance(claim[field], str) or not claim[field].strip():
                raise EvidenceFormatError(f"{context}.{field}: expected non-empty string")
        if not isinstance(claim["status"], str) or claim["status"] not in {
            "proven",
            "conjecture",
            "refuted",
            "open",
            "observed",
        }:
            raise EvidenceFormatError(f"{context}.status: unsupported mathematical status")
        assumptions = claim["assumptions"]
        claim_resources = claim["resources"]
        if not isinstance(assumptions, list) or any(
            not isinstance(value, str) or not value.strip() for value in assumptions
        ):
            raise EvidenceFormatError(f"{context}.assumptions: expected non-empty strings")
        if not isinstance(claim_resources, list) or any(
            not isinstance(value, str) for value in claim_resources
        ):
            raise EvidenceFormatError(f"{context}.resources: expected resource IDs")
        if len(set(claim_resources)) != len(claim_resources):
            raise EvidenceFormatError(f"{context}.resources: duplicate resource ID")
        if not set(claim_resources).issubset({resource_id for resource_id, _, _ in resources}):
            raise EvidenceFormatError(f"{context}: references a resource not pinned by the study")

    return StudyManifest(study_id, version, title, status, tuple(resources), len(claims))


def validate_study_file(path: Path, resource_lock: ResourceLock) -> StudyManifest:
    return validate_study(path.read_bytes(), resource_lock)
