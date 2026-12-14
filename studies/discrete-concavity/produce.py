"""Count fixed-sign images and cross-check the breakpoints in the collision formula."""

from collections import Counter
import json
from math import comb, prod
from pathlib import Path


def lattice(a, b, k, p):
    if 3 * k < 2 * a + b:
        return 1 + 3 * k * (k + 1) // 2 + 3 * p * (k - p)
    eta = int((a - b) % 3 == 0)
    missing = 0
    for c in (a, a + b):
        for y in (k + p, 2 * k - p):
            if c > y:
                missing += 3 * comb(c - y, 2) + eta
    return a * a + a * b + b * b - missing


def check_knots(a, b, k, row):
    """Rebuild up to 72 signed terms from the actual edge/triangle vertices."""
    v, w, t = (a, -b), (b, a + b), (a + b, a)
    weights = Counter()
    for factor, vertices in [(-3, [v]), (1, [v, t]), (1, [w, t])]:
        forms = [(0, 0, 0)] + [(x + y, x - 2 * y, y - 2 * x) for x, y in vertices]
        for r in range(3):
            theta = r - k
            widths = []
            for axis in zip(*forms):
                lower = (-min(axis) - r + 2) // 3
                upper = (3 * k - max(axis) - r) // 3
                theta += lower
                widths.append(upper - lower + 1)
            if min(widths) <= 0:
                continue
            for mask in range(8):
                shift = sum(d for i, d in enumerate(widths) if mask & (1 << i))
                weights[theta + shift] += factor * (-1) ** mask.bit_count()
    for p in range(1, k):
        cumulative = sum(v for j, v in weights.items() if j <= p + 1)
        if (a - b) % 3:
            intervals = sum(
                c - k <= p <= 2 * k - (2 * a + b - c) for c in (a, a + b)
            )
            if cumulative != 3 * intervals:
                raise ValueError(("intervals", a, b, k, p))
        if row[p - 1] - 2 * row[p] + row[p + 1] != cumulative - 6:
            raise ValueError(("P06", a, b, k, p))


def local(factor, m, k, p):
    n = factor[0]
    if len(factor) == 3:
        return lattice(*factor[1:], k, p)
    if n in (9, 27, 81):
        return min(n, 3 * k + (3 if 0 < p < k else 1))
    if (n, m) == (8, 2):
        return min(8, 2 * k + 1 + int(0 < p < k))
    return min(n, k + 1)


def generate(plan):
    profiles = {}
    for a in range(1, plan["lattice_max"] + 1):
        for b in range(a + 1):
            rows = []
            for k in range(a + b + 2):
                row = [lattice(a, b, k, p) for p in range(k + 1)]
                if 2 * a + b <= 3 * k and k < a + b:
                    check_knots(a, b, k, row)
                for p in range(k // 2):
                    threshold = a + b - 1 + int((a - b) % 3 == 0)
                    strict = 3 * k < 2 * a + b or k + p < threshold
                    if (row[p + 1] > row[p]) != strict:
                        raise ValueError(("strictness", a, b, k, p))
                rows.append(row)
            profiles[f"L/{a}/{b}"] = rows
    for n, m, limit, factors in [*plan["power_cases"], plan["outside_case"]]:
        if prod(f[0] for f in factors) != n:
            raise ValueError("factorization mismatch")
        profiles[f"R/{n}/{m}"] = [
            [prod(local(f, m, k, p) for f in factors) for p in range(k + 1)]
            for k in range(limit + 1)
        ]
    return profiles


if __name__ == "__main__":
    plan = json.loads(Path(__file__).with_name("plan.json").read_bytes())
    out = Path("generated")
    out.mkdir()
    (out / "profiles.json").write_text(json.dumps(generate(plan)) + "\n")
