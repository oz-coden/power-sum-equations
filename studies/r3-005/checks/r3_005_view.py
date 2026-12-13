"""Strict saved-view and paired-CSV contracts for the unchanged R3-004 UI.

The source-bound gallery supplies the exact live provenance. Numeric research
data retain their separate R3-005 generation source. This module does not prove
the mathematics or validate arbitrary observation schemas.
"""
from verification.r3_005_inputs import parse_json, csv_rows
from pathlib import Path

from verification.r3_005_exports import validate_csv

ROOT = Path(__file__).resolve().parents[1]
FIELD_TYPES = {
    'version': str, 'P': int, 'm': int, 'p': int, 'q': int,
    'family_id': str, 'generation_sha': str, 'input_hash': str, 'origin': str,
}
LIMITS = {37: 6, 127: 12}


def expected_view(P, p, q):
    """Build an exact live view from a source-bound gallery template."""
    if any(type(value) is not int for value in (P, p, q)):
        raise ValueError('view Subject requires strict integers')
    if P not in LIMITS or not 0 <= p <= LIMITS[P] or not 0 <= q <= LIMITS[P]:
        raise ValueError('view Subject is outside the bounded live examples')
    gallery = parse_json((ROOT / 'research/r3-005/gallery-observations.json').read_bytes())
    templates = [view for view in gallery if type(view.get('P')) is int and view['P'] == P]
    if len(templates) != 1:
        raise ValueError('one source-bound live template is required')
    result = dict(templates[0], p=p, q=q)
    if set(result) != set(FIELD_TYPES) or any(type(result[key]) is not kind for key, kind in FIELD_TYPES.items()):
        raise ValueError('source-bound live template schema mismatch')
    return result


def validate_view(view):
    """Reject missing/unknown fields, loose types and any provenance mismatch."""
    if type(view) is not dict or set(view) != set(FIELD_TYPES):
        raise ValueError('saved view requires the complete exact field set')
    if any(type(view[key]) is not kind for key, kind in FIELD_TYPES.items()):
        raise ValueError('saved view field type mismatch')
    if view != expected_view(view['P'], view['p'], view['q']):
        raise ValueError('saved view Subject or live provenance mismatch')
    return view


def validate_pair(raw_csv, view, subject):
    """Bind a valid view to its ZIP slot/observation and exact CSV semantics."""
    validate_view(view)
    if tuple(view[key] for key in ('P', 'p', 'q')) != subject:
        raise ValueError('saved view does not match the expected observation')
    csv_rows(raw_csv)
    return validate_csv(raw_csv, view)
