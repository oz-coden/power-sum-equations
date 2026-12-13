"""Strict, dependency-free parsers for persisted research evidence."""

from __future__ import annotations

import csv
import io
import json
import math
import re
import zipfile
from collections.abc import Iterable
from pathlib import PurePosixPath
from typing import Any

_MAX_INTEGER_DIGITS = 1_000_000


class EvidenceFormatError(ValueError):
    """Raised when persisted evidence violates its encoding or structure contract."""


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise EvidenceFormatError(f"duplicate JSON key: {key!r}")
        result[key] = value
    return result


def _reject_constant(token: str) -> None:
    raise EvidenceFormatError(f"non-standard JSON numeric constant: {token}")


def _finite_float(token: str) -> float:
    value = float(token)
    if not math.isfinite(value):
        raise EvidenceFormatError(f"non-finite JSON number: {token}")
    return value


def _parse_integer(token: str) -> int:
    negative = token.startswith("-")
    digits = token[1:] if negative else token
    if len(digits) > _MAX_INTEGER_DIGITS:
        raise EvidenceFormatError(
            f"JSON integer digit limit exceeded ({_MAX_INTEGER_DIGITS})"
        )
    value = 0
    for offset in range(0, len(digits), 1000):
        chunk = digits[offset : offset + 1000]
        value = value * (10 ** len(chunk)) + int(chunk)
    return -value if negative else value


def _integer_text(value: int) -> str:
    if value == 0:
        return "0"
    negative = value < 0
    remaining = -value if negative else value
    chunks: list[int] = []
    while remaining:
        remaining, chunk = divmod(remaining, 10**1000)
        chunks.append(chunk)
    digits = str(chunks[-1]) + "".join(
        f"{chunk:01000d}" for chunk in reversed(chunks[:-1])
    )
    return f"-{digits}" if negative else digits


def _canonical_json(value: Any) -> str:
    if value is None:
        return "null"
    if value is True:
        return "true"
    if value is False:
        return "false"
    if isinstance(value, int):
        return _integer_text(value)
    if isinstance(value, float):
        if not math.isfinite(value):
            raise EvidenceFormatError("non-finite float cannot be represented as JSON")
        return json.dumps(value, allow_nan=False, separators=(",", ":"))
    if isinstance(value, str):
        _valid_unicode(value, "JSON string")
        return json.dumps(value, ensure_ascii=True, separators=(",", ":"))
    if isinstance(value, list):
        return "[" + ",".join(_canonical_json(item) for item in value) + "]"
    if isinstance(value, dict):
        if any(not isinstance(key, str) for key in value):
            raise EvidenceFormatError("JSON object keys must be strings")
        return (
            "{"
            + ",".join(
                _canonical_json(key) + ":" + _canonical_json(value[key])
                for key in sorted(value)
            )
            + "}"
        )
    raise EvidenceFormatError(f"unsupported JSON value type: {type(value).__name__}")


def _valid_unicode(value: str, where: str) -> None:
    index = 0
    while index < len(value):
        codepoint = ord(value[index])
        if 0xD800 <= codepoint <= 0xDBFF:
            if index + 1 >= len(value) or not 0xDC00 <= ord(value[index + 1]) <= 0xDFFF:
                raise EvidenceFormatError(f"unpaired Unicode surrogate in {where}")
            index += 2
        elif 0xDC00 <= codepoint <= 0xDFFF:
            raise EvidenceFormatError(f"unpaired Unicode surrogate in {where}")
        else:
            index += 1


def _validate_json_strings(value: Any, where: str = "JSON value") -> None:
    pending = [value]
    while pending:
        current = pending.pop()
        if isinstance(current, str):
            _valid_unicode(current, where)
        elif isinstance(current, list):
            pending.extend(current)
        elif isinstance(current, dict):
            for key, item in current.items():
                _valid_unicode(key, "JSON object key")
                pending.append(item)


def _decode_utf8(payload: bytes | str, source: str, max_bytes: int) -> str:
    if type(max_bytes) is not int or max_bytes < 0:
        raise ValueError("max_bytes must be a nonnegative integer")
    try:
        if isinstance(payload, bytes):
            if len(payload) > max_bytes:
                raise EvidenceFormatError(
                    f"{source}: byte limit exceeded ({max_bytes})"
                )
            text = payload.decode("utf-8", errors="strict")
        elif isinstance(payload, str):
            encoded = payload.encode("utf-8", errors="strict")
            if len(encoded) > max_bytes:
                raise EvidenceFormatError(
                    f"{source}: byte limit exceeded ({max_bytes})"
                )
            text = payload
        else:
            raise TypeError("payload must be bytes or str")
    except EvidenceFormatError:
        raise
    except UnicodeError as error:
        raise EvidenceFormatError(f"{source}: input is not strict UTF-8") from error
    return text


def load_json(
    payload: bytes | str,
    *,
    source: str = "JSON",
    require_object: bool = False,
    max_bytes: int = 64 * 1024 * 1024,
) -> Any:
    """Decode JSON while rejecting ambiguous keys and non-finite numbers."""
    text = _decode_utf8(payload, source, max_bytes)
    try:
        value = json.loads(
            text,
            object_pairs_hook=_unique_object,
            parse_constant=_reject_constant,
            parse_float=_finite_float,
            parse_int=_parse_integer,
        )
    except EvidenceFormatError:
        raise
    except (json.JSONDecodeError, RecursionError, ValueError) as error:
        raise EvidenceFormatError(f"{source}: invalid JSON: {error}") from error
    _validate_json_strings(value)
    if require_object and not isinstance(value, dict):
        raise EvidenceFormatError(f"{source}: expected a JSON object")
    return value


def load_jsonl(
    payload: bytes | str,
    *,
    source: str = "JSONL",
    require_objects: bool = True,
    max_records: int = 100_000,
    max_bytes: int = 256 * 1024 * 1024,
) -> list[Any]:
    """Decode one strict JSON value per non-empty physical line."""
    if type(max_records) is not int or max_records < 0:
        raise ValueError("max_records must be a nonnegative integer")
    text = _decode_utf8(payload, source, max_bytes)
    if not text:
        return []
    records: list[Any] = []
    lines = text.split("\n")
    if lines[-1] == "":
        lines.pop()
    for line_number, line in enumerate(lines, start=1):
        if line.endswith("\r"):
            line = line[:-1]
        if not line.strip():
            raise EvidenceFormatError(f"{source}:{line_number}: blank JSONL record")
        value = load_json(line, source=f"{source}:{line_number}")
        if require_objects and not isinstance(value, dict):
            raise EvidenceFormatError(f"{source}:{line_number}: expected a JSON object")
        records.append(value)
        if len(records) > max_records:
            raise EvidenceFormatError(
                f"{source}: record limit exceeded ({max_records})"
            )
    return records


def canonical_json_bytes(value: Any) -> bytes:
    """Serialize JSON deterministically using exact integers and finite floats only."""
    _validate_json_strings(value)
    try:
        text = _canonical_json(value)
        return (text + "\n").encode("ascii")
    except (TypeError, ValueError, UnicodeError, RecursionError) as error:
        raise EvidenceFormatError(
            f"value cannot be represented as canonical JSON: {error}"
        ) from error


_CANONICAL_INTEGER = re.compile(r"(?:0|-[1-9][0-9]*|[1-9][0-9]*)\Z")


def parse_canonical_integer(text: str, *, field: str = "integer") -> int:
    """Parse base-ten integers without signs, leading zeroes, or negative zero."""
    if not isinstance(text, str) or not _CANONICAL_INTEGER.fullmatch(text):
        raise EvidenceFormatError(f"{field}: expected canonical base-10 integer")
    if len(text.lstrip("-")) > _MAX_INTEGER_DIGITS:
        raise EvidenceFormatError(
            f"{field}: integer digit limit exceeded ({_MAX_INTEGER_DIGITS})"
        )
    return _parse_integer(text)


def parse_csv(
    payload: bytes | str,
    *,
    expected_header: Iterable[str],
    integer_columns: Iterable[str] = (),
    max_rows: int = 100_000,
    max_bytes: int = 256 * 1024 * 1024,
    source: str = "CSV",
) -> tuple[tuple[str, ...], list[dict[str, str | int]]]:
    """Parse CSV with an exact header/width and optional canonical integer columns."""
    if type(max_rows) is not int or max_rows < 0:
        raise ValueError("max_rows must be a nonnegative integer")
    text = _decode_utf8(payload, source, max_bytes)
    expected = tuple(expected_header)
    integers = frozenset(integer_columns)
    if not expected or any(
        not isinstance(column, str) or not column for column in expected
    ):
        raise ValueError("expected_header must contain non-empty strings")
    if len(set(expected)) != len(expected):
        raise ValueError("expected_header contains duplicate names")
    if not integers.issubset(expected):
        raise ValueError("integer_columns must be a subset of expected_header")

    reader = csv.reader(io.StringIO(text, newline=""), strict=True)
    try:
        header = next(reader)
    except StopIteration as error:
        raise EvidenceFormatError(f"{source}: missing CSV header") from error
    except csv.Error as error:
        raise EvidenceFormatError(f"{source}: invalid CSV header: {error}") from error
    if tuple(header) != expected:
        raise EvidenceFormatError(f"{source}: CSV header mismatch")
    if len(set(header)) != len(header):
        raise EvidenceFormatError(f"{source}: duplicate CSV header")

    records: list[dict[str, str | int]] = []
    try:
        for row_number, row in enumerate(reader, start=2):
            if len(row) != len(expected):
                raise EvidenceFormatError(
                    f"{source}:{row_number}: expected {len(expected)} fields, got {len(row)}"
                )
            record: dict[str, str | int] = {}
            for column, value in zip(expected, row, strict=True):
                record[column] = (
                    parse_canonical_integer(
                        value, field=f"{source}:{row_number}:{column}"
                    )
                    if column in integers
                    else value
                )
            records.append(record)
            if len(records) > max_rows:
                raise EvidenceFormatError(f"{source}: row limit exceeded ({max_rows})")
    except csv.Error as error:
        raise EvidenceFormatError(f"{source}: invalid CSV: {error}") from error
    return expected, records


def _safe_zip_name(name: str) -> bool:
    if not name or "\\" in name or "\x00" in name:
        return False
    if any(part in ("", ".", "..") for part in name.split("/")):
        return False
    path = PurePosixPath(name)
    return not path.is_absolute()


def read_zip_members(
    payload: bytes,
    *,
    expected_members: Iterable[str],
    max_archive_bytes: int = 64 * 1024 * 1024,
    max_uncompressed_bytes: int = 256 * 1024 * 1024,
    max_members: int = 10_000,
    source: str = "ZIP",
) -> dict[str, bytes]:
    """Read an exact ZIP member set after validating names, duplicates and size limits."""
    limits = (max_archive_bytes, max_uncompressed_bytes, max_members)
    if any(type(limit) is not int or limit < 0 for limit in limits):
        raise ValueError("ZIP limits must be nonnegative integers")
    if len(payload) > max_archive_bytes:
        raise EvidenceFormatError(f"{source}: compressed size limit exceeded")
    expected = tuple(expected_members)
    if len(set(expected)) != len(expected) or any(
        not _safe_zip_name(name) for name in expected
    ):
        raise ValueError("expected_members must contain unique safe member names")

    try:
        with zipfile.ZipFile(io.BytesIO(payload)) as archive:
            members = archive.infolist()
            if len(members) > max_members:
                raise EvidenceFormatError(f"{source}: member count limit exceeded")
            names = [member.orig_filename for member in members]
            if any(m.filename != m.orig_filename for m in members):
                raise EvidenceFormatError("normalized ZIP member")
            if len(set(names)) != len(names):
                raise EvidenceFormatError(f"{source}: duplicate ZIP member")
            if any(
                not _safe_zip_name(name) or member.is_dir()
                for name, member in zip(names, members, strict=True)
            ):
                raise EvidenceFormatError(f"{source}: unsafe or directory ZIP member")
            if any(member.flag_bits & 0x1 for member in members):
                raise EvidenceFormatError(
                    f"{source}: encrypted ZIP members are unsupported"
                )
            actual = set(names)
            wanted = set(expected)
            missing = wanted - actual
            unknown = actual - wanted
            if missing or unknown:
                raise EvidenceFormatError(
                    f"{source}: ZIP member set mismatch (missing={sorted(missing)}, unknown={sorted(unknown)})"
                )
            total_size = sum(member.file_size for member in members)
            if total_size > max_uncompressed_bytes:
                raise EvidenceFormatError(f"{source}: uncompressed size limit exceeded")
            result: dict[str, bytes] = {}
            for name in expected:
                content = archive.read(archive.getinfo(name))
                if len(content) != archive.getinfo(name).file_size:
                    raise EvidenceFormatError(
                        f"{source}: ZIP member size mismatch: {name}"
                    )
                result[name] = content
            return result
    except EvidenceFormatError:
        raise
    except (OSError, RuntimeError, zipfile.BadZipFile, zipfile.LargeZipFile) as error:
        raise EvidenceFormatError(f"{source}: invalid ZIP: {error}") from error
