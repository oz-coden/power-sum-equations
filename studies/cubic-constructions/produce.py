"""Exact integer and residue solutions for the cubic equation. Python 3.12."""

import csv
import json
import resource
import signal
import sys
from bisect import bisect_left, bisect_right
from collections import Counter
from math import gcd, isqrt
from pathlib import Path
from time import perf_counter


def focus(height, sieve=False):
    """Use the two smallest subtrahends as a hash key. Keep collisions."""
    cubes = [i**3 for i in range(height + 1)]
    pairs = {}
    for b in range(2, height + 1, 3):
        for a in range(2, b + 1, 3):
            pairs.setdefault(cubes[a] + cubes[b], []).append((a, b))
    probes = 0
    hits = []
    for x in range(1, height + 1, 3):
        for d in range(x - 2, 1, -3):
            target = cubes[x] - cubes[d] - 4
            if target > 2 * cubes[d]:
                break
            if sieve and (x - d) % 7 == 0:
                continue
            probes += 1
            for a, b in pairs.get(target, ()):
                if b <= d:
                    hits.append((x, a, b, d))
    return sorted(hits), sum(map(len, pairs.values())), probes


def gap_two(height):
    """6(d+1)^2 = a^3+b^3+2. Stop once even a=0 is too large."""
    limit = 6 * (height - 1) ** 2
    hits = []
    for b in range(height + 1):
        if b**3 + 2 > limit:
            break
        for a in range(b + 1):
            value = a**3 + b**3 + 2
            if value > limit:
                break
            z = isqrt(value // 6)
            if 6 * z * z == value and b < z:
                hits.append((z + 1, a, b, z - 1))
    return sorted(hits)


def survey(spec):
    low, high, height = spec["low"], spec["high"], spec["height"]
    cubes = [i**3 for i in range(height + 1)]
    sums = sorted((cubes[a] + cubes[b], a, b) for b in range(height + 1) for a in range(b + 1))
    keys = [t[0] for t in sums]
    solutions = []
    for x in range(height + 1):
        for d in range(height + 1):
            diff = cubes[x] - cubes[d]
            if diff < low:
                break
            if diff > high + 2 * cubes[d]:
                continue
            start = bisect_left(keys, diff - high)
            stop = bisect_right(keys, diff - low)
            for value, a, b in sums[start:stop]:
                if b <= d:
                    solutions.append((diff - value, x, a, b, d))
    return sorted(solutions)


def local(n):
    pair = Counter((a**3 + b**3) % n for a in range(n) for b in range(n))
    table = []
    for h in range(n):
        diff = Counter(((d + h) ** 3 - d**3) % n for d in range(n))
        row = [0] * n
        for t, m in diff.items():
            for v, w in pair.items():
                row[(t - v) % n] += m * w
        table.append(row)
    return table


def examples(spec):
    a, b = 63, 9
    pell = []
    for _ in range(spec["pell_steps"] + 1):
        pell.append(((a + 5) // 2, (a - 5) // 2, (37 - b) // 2, (37 + b) // 2))
        a, b = 9249 * a + 25160 * b, 3400 * a + 9249 * b
    families = [
        (u * (6 * t**3 + 1), 6 * u * t**2, v, u * (6 * t**3 - 1))
        for u, v in spec["family_parameters"]
        for t in range(1, spec["last_t"] + 1)
    ]
    return pell, families


def minima(rows, spec):
    best = {c: [None] * 5 for c in range(spec["low"], spec["high"] + 1)}
    for c, x, a, b, d in rows:
        primitive = gcd(x, a, b, d) == 1
        free = x not in (a, b, d)
        positive = min(x, a) > 0
        tests = [True, primitive, free, positive, primitive and free and positive]
        for i, keep in enumerate(tests):
            if keep and (best[c][i] is None or max(x, d) < best[c][i][0]):
                best[c][i] = (max(x, d), x, a, b, d)
    return list(best.values())


def slices(spec):
    rows = []
    for u in range(1, spec["max_u"] + 1):
        k = max(i for i in range(1, 6*u+1) if (6*u) % i**3 == 0)
        w = 6*u // k**3
        n = k + 1
        while w*n**3 + u <= spec["height"]:
            x, b, d = w*n**3 + u, w*k*n**2, w*n**3 - u
            if b <= d:
                for a in range(1, min(b, spec["max_a"]) + 1):
                    rows.append((u, a, x, b, d, gcd(a, u, w*n) == 1))
            n += 1
    return sorted(rows)


def unit(n):
    """Convergents of sqrt(n), squared if parity requires it. n nonsquare."""
    root = isqrt(n)
    m, den, q = 0, 1, root
    old_u, u, old_v, v = 1, q, 0, 1
    while u*u - n*v*v != 1:
        m = den*q - m
        den = (n - m*m) // den
        q = (root + m) // den
        old_u, u, old_v, v = u, q*u + old_u, v, q*v + old_v
    return (u, v) if v % 2 == 0 else (2*u*u - 1, 2*u*v)


def seeds(rows):
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["c", "x", "a", "b", "d", "D", "U", "V"])
    done = set()
    for c, x, a, b, d in rows:
        if c in done or x <= d or not a or gcd(x, a, b, d) != 1:
            continue
        n = (x-d)*(a+b)
        if isqrt(n)**2 != n:
            writer.writerow([c, x, a, b, d, n, *unit(n)])
            done.add(c)


def export(data, profiles):
    writer = csv.writer(sys.stdout, lineterminator="\n")
    if profiles:
        writer.writerow(["c", *profiles, "x", "a", "b", "d", "strict_x", "strict_a",
                         "strict_b", "strict_d"])
        for c, line in enumerate(data["minima"], data["scope"]["survey"]["low"]):
            writer.writerow([c, *[z[0] for z in line], *line[0][1:], *line[-1][1:]])
    else:
        writer.writerow(["x", "a", "b", "d", "gap", "ordered"])
        for x, a, b, d in data["focus"]:
            size = len({a, b, d})
            writer.writerow([x, a, b, d, x - d, [0, 1, 3, 6][size]])


if __name__ == "__main__":
    signal.alarm(120)
    resource.setrlimit(resource.RLIMIT_AS, (512 << 20, 512 << 20))
    plan = json.loads(Path(__file__).with_name("plan.json").read_bytes())
    height = plan["focus"]["height"]
    path = Path("generated/cubes.json")
    if sys.argv[1:] in (["--focus"], ["--minima"]):
        export(json.loads(path.read_bytes()), plan["profiles"] if sys.argv[1] == "--minima" else [])
    elif sys.argv[1:] == ["--seeds"]:
        seeds(json.loads(path.read_bytes())["survey"])
    elif sys.argv[1:] == ["--bench"]:
        baseline = [tuple(z) for z in json.loads(path.read_bytes())["focus"]]
        for i in range(3):
            for sieve in (False, True) if i != 1 else (True, False):
                start = perf_counter()
                hits, pairs, probes = focus(height, sieve)
                print(sieve, pairs, probes, len(hits), perf_counter() - start)
                if hits != baseline:
                    raise ValueError("different solutions")
    else:
        rows = survey(plan["survey"])
        result = {
            "scope": plan,
            "focus": focus(height)[0],
            "gap_two": gap_two(height),
            "survey": rows,
            "minima": minima(rows, plan["survey"]),
            "local": {str(n): local(n) for n in plan["local_moduli"]},
            "examples": examples(plan["examples"]),
            "slices": slices(plan["followup"]),
        }
        path.parent.mkdir()
        path.write_text(json.dumps(result) + "\n")
