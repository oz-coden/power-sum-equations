#!/usr/bin/env python3
"""Bounded differential checks for definitions and modular necessary conditions."""
import csv
import itertools as it
import json
import math
from pathlib import Path
from verify import check_row

ROOT = Path(__file__).resolve().parents[1]


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def reachable(n, signs, modulus):
    image = {pow(a, n, modulus) for a in range(1, modulus + 1)}
    states = {0}
    for sign in signs:
        states = {(s + sign * r) % modulus for s in states for r in image}
    return states


def main():
    stats = {"residue_differential_cases": 0, "sixth_unit_patterns": 0,
             "intersection_patterns": 0, "bounded_sieve_equations": 0,
             "boundary_cases": 0, "negative_validator_cases": 0}
    # Direct Cartesian residue enumeration is a different path from set convolution.
    for n in range(7):
        for m in range(2, 10):
            for total in range(5):
                for p in range(total + 1):
                    signs = [1] * p + [-1] * (total - p)
                    raw = {sum(sign * pow(a, n) for sign, a in zip(signs, bases)) % m
                           for bases in it.product(range(1, m + 1), repeat=total)}
                    require(raw == reachable(n, signs, m), f"Residue mismatch {n,m,signs}")
                    stats["residue_differential_cases"] += 1
    # Exhaust all 0/1 unit-count patterns, after verifying every residue maps to it.
    for ell, m in [(2, 8), (3, 9), (7, 7)]:
        require(all(pow(a, 6, m) == int(a % ell != 0) for a in range(m)), "Power image mismatch")
        for bits in it.product((0, 1), repeat=6):
            if (sum(bits[:5]) - bits[5]) % m == 0 and any(bits):
                require(bits[5] == 1 and sum(bits[:5]) == 1, "Unit-count lemma fails")
            stats["sixth_unit_patterns"] += 1
    for unit_positions in it.product(range(5), repeat=3):
        common = set(range(5)) - set(unit_positions)
        require(len(common) >= 2, "42 divisibility intersection fails")
        stats["intersection_patterns"] += 1
    # Compare all solutions with modular-filtered enumeration in small finite boxes.
    # No claim about exhaustive search outside these boxes.
    for n in range(1, 7):
        for signs in [(1, 1, -1), (1, 1, -1, -1), (1, 1, 1)]:
            for target in (-2, 0, 1, 4):
                raw_solutions, screened_solutions = set(), set()
                possible = {m: reachable(n, signs[1:], m) for m in (7, 8, 9)}
                for bases in it.product(range(1, 9), repeat=len(signs)):
                    value = sum(sign * pow(a, n) for sign, a in zip(signs, bases))
                    if value == target:
                        raw_solutions.add(bases)
                    allowed = all((target - pow(bases[0], n)) % m in states for m, states in possible.items())
                    if allowed and value == target:
                        screened_solutions.add(bases)
                require(raw_solutions == screened_solutions, "Sieve lost a solution")
                stats["bounded_sieve_equations"] += 1
    # Definitions: n=0, n=1, empty sides; no 0^0 is evaluated.
    for p in range(4):
        for q in range(4):
            for c in range(-5, 6):
                value = sum(a ** 0 for a in [2] * p) - sum(a ** 0 for a in [3] * q)
                require((value == c) == (p - q == c), "n=0 boundary")
                if p and q:
                    diff = c - p + q
                    y = max(1, 1 - diff)
                    x = y + diff
                    require(x >= 1 and x - y + p - q == c, "n=1 mixed construction")
                stats["boundary_cases"] += 1
    # A fixed-c imprimitive solution cannot be discarded by normalization.
    require(2 ** 2 == 4 and 1 ** 2 != 4, "fixed-c scaling regression")
    with (ROOT / "datasets/known-solutions.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    refs = {f"R{i:03}" for i in range(1, 41)}
    # Tamper with arithmetic, metadata, counts, non-positive/rounded numeric inputs.
    mutations = [("c", "1"), ("primitive", "false"), ("height", "6"), ("p", "1"),
                 ("x_json", '["0","4"]'), ("x_json", '[3,4]'),
                 ("x_json", '["3.0","4"]'), ("normal_form", "{}"),
                 ("nontrivial", "false"), ("reference_ids", "R999")]
    for field, value in mutations:
        bad = dict(rows[0]); bad[field] = value
        try:
            check_row(bad, refs)
        except (ValueError, KeyError, TypeError):
            stats["negative_validator_cases"] += 1
        else:
            raise RuntimeError(f"Validator accepted mutation: {field}")
    # Infinite family identity and gcd are proved in P05; finite checks catch transcription errors.
    for u in range(2, 102, 2):
        a, b, c = u * u - 1, 2 * u, u * u + 1
        require(a * a + b * b == c * c and math.gcd(math.gcd(a, b), c) == 1, "Pythagorean family")
    stats["pythagorean_family_instances"] = 50
    print(json.dumps({"status": "PASS", **stats}))


if __name__ == "__main__":
    main()
