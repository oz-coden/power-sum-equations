"""Reproducibility infrastructure for Power-Sum Equations research."""

from .resources import ResourceLock, ResourceResolver, load_lock
from .strict import (
    EvidenceFormatError,
    canonical_json_bytes,
    load_json,
    load_jsonl,
    parse_canonical_integer,
    parse_csv,
    read_zip_members,
)
from .studies import StudyManifest, validate_study

__all__ = [
    "EvidenceFormatError",
    "ResourceLock",
    "ResourceResolver",
    "StudyManifest",
    "canonical_json_bytes",
    "load_json",
    "load_jsonl",
    "load_lock",
    "parse_canonical_integer",
    "parse_csv",
    "read_zip_members",
    "validate_study",
]
