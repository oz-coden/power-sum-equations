#!/usr/bin/env python3
"""Validate the curated CSV using exact Python integers; no external dependencies."""
import argparse
import csv
import json
import math
import re
from functools import reduce
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DECIMAL = re.compile(r"-?(0|[1-9][0-9]*)\Z")


def integer(text):
    if not isinstance(text, str) or not DECIMAL.fullmatch(text) or text == "-0":
        raise ValueError(f"Not a canonical decimal integer: {text!r}")
    return int(text)


def bases(text):
    parsed = json.loads(text)
    if not isinstance(parsed, list):
        raise ValueError("Base list must be a JSON array")
    values = [integer(v) for v in parsed]
    if any(v <= 0 for v in values):
        raise ValueError("Only positive bases are supported by this dataset")
    return values


def check_row(row, reference_ids):
    n, p, q, c = (integer(row[k]) for k in ("n", "p", "q", "c"))
    if min(n, p, q) < 0:
        raise ValueError("n, p and q must be nonnegative")
    if row["domain"] != "positive":
        raise ValueError("Unsupported domain")
    x, y = bases(row["x_json"]), bases(row["y_json"])
    if (len(x), len(y)) != (p, q):
        raise ValueError("Term counts do not match p and q")
    if x != sorted(x) or y != sorted(y):
        raise ValueError("Sides must be sorted")
    if p == q and c == 0 and tuple(x) > tuple(y):
        raise ValueError("Side-exchange canonical order violated")
    canonical = json.dumps({"x": list(map(str, x)), "y": list(map(str, y))}, separators=(",", ":"))
    if row["normal_form"] != canonical:
        raise ValueError("Stored normal form differs from bases")
    residual = sum(pow(a, n) for a in x) - sum(pow(a, n) for a in y) - c
    if residual:
        raise ValueError(f"Identity failed: residual={residual}")
    g = reduce(math.gcd, x + y, 0)
    expected = {
        "primitive": (str(g == 1).lower() if g else "not_applicable"),
        "nontrivial": str(not (c == 0 and x == y)).lower(),
        "cancellation_reduced": str(not (set(x) & set(y))).lower(),
        "height": str(max(x + y)) if x + y else "",
        "exact_verified": "true",
    }
    for key, val in expected.items():
        if row[key] != val:
            raise ValueError(f"Incorrect {key}: expected {val!r}")
    if row["minimality_status"] not in {"not_claimed", "reported_minimal", "reported_minimal_common_sum"}:
        raise ValueError("Unsupported minimality assertion")
    for ref in filter(None, row["reference_ids"].split(";")):
        if ref not in reference_ids:
            raise ValueError(f"Unknown reference: {ref}")
    bit_length = max([abs(c).bit_length()] + [pow(a, n).bit_length() for a in x + y])
    return (n, p, q, c, tuple(x), tuple(y)), {
        "solution_id": row["solution_id"], "residual": str(residual),
        "gcd": str(g) if g else None, "height": expected["height"] or None,
        "largest_term_bits": bit_length, "verified": True,
    }


def verify(path):
    with (ROOT / "research/references/references.csv").open(encoding="utf-8", newline="") as f:
        refs = {r["reference_id"] for r in csv.DictReader(f)}
    with path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        raise ValueError("Empty dataset")
    ids, identities, results = set(), set(), []
    for row in rows:
        sid = row["solution_id"]
        if not re.fullmatch(r"S[0-9]{3}", sid) or sid in ids:
            raise ValueError(f"Invalid or duplicate solution ID {sid}")
        ids.add(sid)
        try:
            identity, result = check_row(row, refs)
        except (ValueError, KeyError, TypeError) as exc:
            raise ValueError(f"{sid}: {exc}") from exc
        if identity in identities:
            raise ValueError(f"Duplicate normalized identity: {sid}")
        identities.add(identity)
        results.append(result)
    return {"status": "PASS", "solutions": len(results), "method": "Python int pow, exact sums, gcd", "results": results}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, default=ROOT / "datasets/known-solutions.csv")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = verify(args.dataset)
    if args.output:
        args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "solutions": report["solutions"]}))
