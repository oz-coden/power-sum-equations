"""Lossless checks at the R3-005 evidence boundary, before view/CSV semantics."""

from lab.strict import EvidenceFormatError, load_json, parse_csv, read_zip_members

SUBJECTS = ((37, 3, 3), (127, 6, 6))
STEMS = tuple("-".join(map(str, subject)) for subject in SUBJECTS)
MEMBERS = tuple(stem + suffix for stem in STEMS for suffix in (".csv", ".json"))
HEADER = ["u", "v", "residue", "positive_counts", "negative_counts"]


class JSONInputError(ValueError):
    pass


class ArchiveInputError(ValueError):
    pass


class CSVInputError(ValueError):
    pass


def parse_json(raw):
    try:
        return load_json(raw)
    except EvidenceFormatError as error:
        raise JSONInputError(str(error)) from error


def read_exports(raw):
    try:
        return read_zip_members(raw, expected_members=MEMBERS)
    except EvidenceFormatError as error:
        raise ArchiveInputError(str(error)) from error


def csv_rows(raw):
    try:
        _, rows = parse_csv(raw, expected_header=HEADER)
    except EvidenceFormatError as error:
        raise CSVInputError(str(error)) from error
    if not rows or any(
        not all(row.values()) or list(row.values()) == HEADER for row in rows
    ):
        raise CSVInputError("missing or repeated data")
    return rows
