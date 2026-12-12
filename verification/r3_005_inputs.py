"""Lossless checks at the R3-005 evidence boundary, before view/CSV semantics."""
import csv
import io
import json
import math
import zipfile
from collections import Counter

SUBJECTS = ((37, 3, 3), (127, 6, 6))
STEMS = tuple('-'.join(map(str, subject)) for subject in SUBJECTS)
MEMBERS = tuple(stem + suffix for stem in STEMS for suffix in ('.csv', '.json'))
HEADER = ['u', 'v', 'residue', 'positive_counts', 'negative_counts']


class JSONInputError(ValueError):
    pass


class ArchiveInputError(ValueError):
    pass


class CSVInputError(ValueError):
    pass


def _constant(token):
    raise JSONInputError(f'non-standard numeric constant: {token}')


def _number(token):
    result = float(token)
    if not math.isfinite(result):
        raise JSONInputError('non-finite parsed number')
    return result


def _object(pairs):
    # Names have already been unescaped. Check each object before building a dict.
    names = set()
    for key, _ in pairs:
        if key in names:
            raise JSONInputError(f'duplicate JSON key: {key!r}')
        names.add(key)
    return dict(pairs)


def parse_json(raw):
    """Exactly one UTF-8 JSON value. Callers enforce the appropriate schema."""
    try:
        return json.loads(raw.decode('utf-8'), parse_constant=_constant,
                          parse_float=_number, object_pairs_hook=_object)
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise JSONInputError(str(error)) from error


def read_exports(raw):
    """Check all central-directory entries, including multiplicity, before reading."""
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        infos = archive.infolist()
        # ZipInfo.filename may have been truncated at NUL or path-normalized.
        if (Counter(item.orig_filename for item in infos) != Counter(MEMBERS)
                or any(item.filename != item.orig_filename for item in infos)):
            raise ArchiveInputError('expected exactly one of each of the four export members')
        # Reading each ZipInfo in full checks local names and CRC as well.
        return {item.filename: archive.read(item) for item in infos}


def csv_rows(raw):
    """Check every row before any mapping to the five named fields."""
    try:
        reader = csv.reader(io.StringIO(raw.decode('utf-8'), newline=''), strict=True)
        if next(reader, None) != HEADER:
            raise CSVInputError('incorrect or repeated CSV header fields')
        result = []
        for row in reader:
            if len(row) != len(HEADER) or not all(row) or row == HEADER:
                raise CSVInputError(f'expected five nonempty data fields at line {reader.line_num}')
            result.append(dict(zip(HEADER, row, strict=True)))
        if not result:
            raise CSVInputError('missing CSV data')
        return result
    except (UnicodeDecodeError, csv.Error) as error:
        raise CSVInputError(str(error)) from error
