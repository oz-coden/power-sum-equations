"""Shared command-line input and output checks."""

from itertools import combinations
from pathlib import Path


def require_distinct_paths(*paths: Path | None) -> None:
    """Reject aliases before any command creates a file or updates a checkpoint."""
    for left, right in combinations((p for p in paths if p is not None), 2):
        if left.resolve() == right.resolve() or (
            left.exists() and right.exists() and left.samefile(right)
        ):
            raise ValueError(f"Input and output paths must be distinct: {left} and {right}")
