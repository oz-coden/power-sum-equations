#!/usr/bin/env python3
"""Bounded regressions for Phase 0 audit M01/L01; not a production searcher."""
import csv
import itertools as it
import json
from pathlib import Path

from verify import check_row

ROOT = Path(__file__).resolve().parents[1]


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def indecomposable(n, x, y):
    """Existence-only DP over combined labelled terms, with cardinality retained."""
    terms = [a ** n for a in x] + [-a ** n for a in y]
    states = {(0, 0)}
    for term in terms:
        states |= {(count + 1, total + term) for count, total in states}
    return not any((count, 0) in states for count in range(1, len(terms)))


def direct_indecomposable(n, x, y):
    """Independent reference: all proper index masks and repeated multiplication."""
    terms = []
    for sign, bases in ((1, x), (-1, y)):
        for base in bases:
            term = sign
            for _ in range(n):
                term *= base
            terms.append(term)
    for mask in range(1, (1 << len(terms)) - 1):
        if sum(term for i, term in enumerate(terms) if mask & (1 << i)) == 0:
            return False
    return True


def properties(n, x, y):
    return (indecomposable(n, x, y), not bool(set(x) & set(y)), sorted(x) != sorted(y))


def main():
    stats = {"explicit_boundary_cases": 0, "subset_differential_cases": 0,
             "guarded_implication_cases": 0, "height_order_problems": 0,
             "dataset_records_retained": 0}
    # Expected fields: indecomposable, cancellation_reduced, nontrivial.
    # In an actual solution c=F_n(X,Y); permutation-triviality is exactly X=Y.
    fixtures = [
        (2, [1], [1], (True, False, False)),  # M01: zero sum is the entire pair.
        (0, [], [], (True, True, False)),
        (2, [], [], (True, True, False)),
        (0, [2], [], (True, True, True)),
        (2, [2], [], (True, True, True)),  # Fixed c=4 imprimitive solution.
        (1, [], [1, 2], (True, True, True)),
        (2, [1, 5], [1, 5], (False, False, False)),
        (2, [1, 2], [1], (False, False, True)),  # All of Y may be selected.
        (2, [3, 4, 8, 15], [5, 17], (False, True, True)),
        (0, [1], [2], (True, True, True)),
        (0, [1, 3], [2], (False, True, True)),
        (0, [1, 1], [1, 1], (False, False, False)),
        (1, [2], [2], (True, False, False)),
        (3, [1, 2], [1, 2], (False, False, False)),
        (2, [3, 4], [5], (True, True, True)),
        (2, [2, 2], [], (True, True, True)),
    ]
    for n, x, y, expected in fixtures:
        require(properties(n, x, y) == expected, f"Boundary classification {n,x,y}")
        stats["explicit_boundary_cases"] += 1
    # Every tuple is a solution to the fixed integer target c=F_n(X,Y).
    # Repeated bases have distinct positions; an empty selected side is allowed.
    for n in range(7):
        for total in range(7):
            for p in range(total + 1):
                for bases in it.product(range(1, 4), repeat=total):
                    x, y = bases[:p], bases[p:]
                    result, reduced, nontrivial = properties(n, x, y)
                    require(result == direct_indecomposable(n, x, y), "Subset algorithms differ")
                    stats["subset_differential_cases"] += 1
                    if nontrivial and total:
                        require(not result or reduced, "Guarded implication fails")
                        stats["guarded_implication_cases"] += 1
                    require((result and not reduced) == (len(x) == len(y) == 1 and x == y),
                            "Unexpected cancellation exception")

    # L01: same positive fixed (n,p,q,c), q=1,c=0,n>=1.
    # Check both numeric ordering and the unchanged tuple tie-break.
    for n in range(1, 7):
        for p in range(1, 4):
            solutions = []
            for x in it.combinations_with_replacement(range(1, 13), p):
                w = sum(a ** n for a in x)
                for y in range(1, 13):
                    if w == y ** n:
                        height = max((*x, y))
                        require(height == y and w == height ** n, "Positive height relation")
                        solutions.append((height, w, x, (y,)))
            by_height = sorted(solutions, key=lambda z: (z[0], z[2], z[3]))
            by_sum = sorted(solutions, key=lambda z: (z[1], z[2], z[3]))
            require(by_height == by_sum, "One-term-side order differs")
            stats["height_order_problems"] += 1
    require(1 ** 0 == 2 ** 0 == 3 ** 0 and max(1, 2) != max(1, 3), "Degree-zero counterexample")
    # q>1: common-sum order can reverse height order even at positive degree.
    require(1 ** 2 + 7 ** 2 == 5 ** 2 + 5 ** 2 == 50, "Multiterm first identity")
    require(6 ** 2 + 6 ** 2 == 72 and 50 < 72 and 7 > 6, "Multiterm order counterexample")
    # c!=0: target-side base need not equal height.
    require(2 ** 2 - 1 ** 2 == 3 and max(2, 1) != 1, "Nonzero-c exclusion")

    with (ROOT / "datasets/known-solutions.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    with (ROOT / "research/references/references.csv").open(encoding="utf-8", newline="") as f:
        refs = {r["reference_id"] for r in csv.DictReader(f)}
    for row in rows:
        check_row(row, refs)  # No indecomposability filtering is added to acceptance.
        stats["dataset_records_retained"] += 1
    require(stats["dataset_records_retained"] == 27, "Unexpected baseline dataset size")
    print(json.dumps({"status": "PASS", **stats}))


if __name__ == "__main__":
    main()
