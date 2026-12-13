"""Exact reachability without collision formulas, lattice thresholds or CRT."""

import hashlib
import json
from math import gcd
from pathlib import Path
import sys


def enumerate_rows(zero, step, last):
    # The first entry adds a minus sign. All others add a plus to the previous row.
    prev = [zero]
    rows = [[1]]
    for _ in range(last):
        prev = [step(prev[0], -1)] + [step(s, 1) for s in prev]
        rows.append([len(s) if isinstance(s, set) else s.bit_count() for s in prev])
    return rows


def quotient(a, b):
    # adj(B) x mod det(B) labels a coset, even for a noncyclic quotient.
    n = a * a + a * b + b * b
    steps = [(0, 0), (a + b, b), (-b, a), (-a, -a - b)]

    def step(points, sign):
        return {
            ((x + sign * u) % n, (y + sign * v) % n)
            for x, y in points
            for u, v in steps
        }

    return enumerate_rows({(0, 0)}, step, a + b + 1)


def modular(n, m, limit, order):
    residues, units = set(), set()
    for x in range(n):
        y = pow(x, m, n)
        residues.add(y)
        if gcd(x, n) == 1:
            units.add(y)
    if len(units) != order:
        raise ValueError(("unit image", n, m))
    mask = (1 << n) - 1

    def step(bits, sign):
        result = 0
        for y in residues:
            shift = (sign * y) % n
            result |= ((bits << shift) & mask) | (bits >> (n - shift))
        return result

    return enumerate_rows(1, step, limit)


def check_shape(key, rows):
    for k, row in enumerate(rows):
        if row != row[::-1] or max(row) != row[k // 2] or min(row) != row[0]:
            raise ValueError(("extrema", key, k))
        if any(row[i] > row[i + 1] for i in range(k // 2)):
            raise ValueError(("monotonicity", key, k))
        if any(x + z > 2 * y for x, y, z in zip(row, row[1:], row[2:])):
            raise ValueError(("curvature", key, k))


def expected(plan):
    data = {}
    for a in range(1, plan["lattice_max"] + 1):
        for b in range(a + 1):
            data[f"L/{a}/{b}"] = quotient(a, b)
    for n, m, limit, _ in plan["power_cases"]:
        data[f"R/{n}/{m}"] = modular(n, m, limit, 3)
    for key, rows in data.items():
        check_shape(key, rows)
    n, m, limit, _ = plan["outside_case"]
    rows = modular(n, m, limit, 9)
    x, y, z = rows[17][:3]
    if x + z - 2 * y != 75:
        raise ValueError("outside witness")
    data[f"R/{n}/{m}"] = rows
    return data


if __name__ == "__main__":
    values = expected(json.loads(Path(__file__).with_name("plan.json").read_bytes()))
    name = "profiles.json"
    if sys.argv[1:] == ["--expected"]:
        print(json.dumps({name: values}))
    else:
        raw = (Path("generated") / name).read_bytes()
        if json.dumps(json.loads(raw), sort_keys=True) != json.dumps(values, sort_keys=True):
            raise ValueError("profile differs from direct reachability")
        print(json.dumps({name: hashlib.sha256(raw).hexdigest()}))
