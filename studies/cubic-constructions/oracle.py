"""Independent verification by monotone streams, inverse cubes and direct counting."""

import csv
import json
import resource
import signal
import sys
from bisect import bisect_left
from hashlib import sha256
from heapq import merge
from itertools import groupby, product
from math import gcd, isqrt
from pathlib import Path


def differences(x, negatives):
    for a in negatives:
        yield x**3 - a**3, x, a


def sums(b, negatives):
    for d in negatives:
        if d >= b:
            yield b**3 + d**3 + 4, b, d


def focus(height):
    # Independent split (x,a)|(b,d). Select bases by their actual cubes.
    pos = [x for x in range(height + 1) if x**3 % 9 == 1]
    neg = [y for y in range(height + 1) if y**3 % 9 == 8]
    left = merge(*(differences(x, reversed(neg)) for x in pos))
    right = merge(*(sums(b, neg) for b in neg))
    groups = groupby(right, key=lambda z: z[0])
    key, block = next(groups)
    result = []
    for value, pairs in groupby(left, key=lambda z: z[0]):
        if value < key:
            continue
        while key < value:
            key, block = next(groups, (None, None))
            if key is None:
                return sorted(result)
        if key == value:
            for (_, x, a), (_, b, d) in product(pairs, block):
                if a <= b:
                    result.append((x, a, b, d))
    return sorted(result)


def survey(spec):
    # For every triple, take all cubes in the closed target interval.
    h = spec["height"]
    powers = [x * x * x for x in range(h + 1)]
    out = []
    for d in range(h + 1):
        for b in range(d + 1):
            total = powers[b] + powers[d]
            for a in range(b + 1):
                s = total + powers[a]
                x = bisect_left(powers, s + spec["low"])
                while x <= h and powers[x] <= s + spec["high"]:
                    out.append((powers[x] - s, x, a, b, d))
                    x += 1
    return sorted(out)


def minima(rows, spec):
    groups = {k: [] for k in range(spec["low"], spec["high"] + 1)}
    for c, *z in rows:
        groups[c].append((max(z), *z))

    def allowed(z):
        _, x, *neg = z
        conditions = [gcd(x, *neg) == 1, not any(y == x for y in neg), 0 not in z[1:]]
        return [True, *conditions, all(conditions)]

    return [[min((z for z in group if allowed(z)[i]), default=None) for i in range(5)]
            for group in groups.values()]


def admissible(h, c):
    r = (c + 4) % 9 - 4
    if (h % 3 == 0 and abs(r) > 2) or (abs(r) == 4 and (h + r) % 3):
        return False
    return h % 7 != 0 or c % 7 not in (3, 4)


def local(n):
    powers = [x**3 % n for x in range(n)]
    table = [[0] * n for _ in range(n)]
    for x in range(n):
        for d in range(n):
            row = table[(x - d) % n]
            for a in powers:
                v = powers[x] - powers[d] - a
                for b in powers:
                    row[(v - b) % n] += 1
    for h, row in enumerate(table):
        if n == 63 and any(bool(v) != admissible(h, c) for c, v in enumerate(row)):
            raise ValueError("local criterion failed")
        if n in (9, 27, 81) and row[4] != (n**2 // 3 if h % 3 == 2 else 0):
            raise ValueError("wrong 3-adic count")
        if n in (7, 49):
            weight = [0, 21, 21, 42, 21, 42, 42][h % 7]
            if row[4] != weight * (n // 7) ** 2:
                raise ValueError("wrong 7-adic count")
    return table


def examples(spec):
    # Powers of the unit by binomial expansion, independent of the recurrence.
    from math import comb

    pell = []
    for n in range(spec["pell_steps"] + 1):
        coeff = [sum(comb(n, i) * 9249 ** (n-i) * 680**i * 185 ** (i//2)
                     for i in range(r, n+1, 2)) for r in (0, 1)]
        u, v = coeff
        x = (5 + 63*u + 333*v) // 2
        a = (37 - 315*v - 9*u) // 2
        z = (x, x-5, a, 37-a)
        if x**3 - sum(y**3 for y in z[1:]) != 4 or (a < 0) != (n > 0):
            raise ValueError("Pell value or sign")
        pell.append(z)
    families = []
    for u, v in spec["family_parameters"]:
        for t in range(1, spec["last_t"] + 1):
            a = 6 * u * t * t
            z = (t*a + u, a, v, t*a - u)
            if z[0]**3 - sum(y**3 for y in z[1:]) != 2*u**3 - v**3 or gcd(*z) != gcd(u, v):
                raise ValueError("family value or common divisor")
            families.append(z)
    return pell, families


def slices(spec):
    # For each x, invert b^3 on the finite box, then enforce the order.
    roots = {b**3: b for b in range(spec["height"] + 1)}
    rows = []
    for u in range(1, spec["max_u"] + 1):
        for a in range(1, spec["max_a"] + 1):
            c = 2*u**3 - a**3
            for x in range(2*u, spec["height"] + 1):
                d = x - 2*u
                b = roots.get(x**3 - d**3 - a**3 - c)
                if b is not None and a <= b <= d:
                    rows.append((u, a, x, b, d, gcd(x, a, b, d) == 1))
    return rows


def check_tables(expected):
    def read(name):
        with Path(__file__).with_name(name).open() as stream:
            reader = csv.reader(stream)
            next(reader)
            return [list(map(int, row)) for row in reader]

    focus_rows = []
    for x, a, b, d in expected["focus"]:
        weight = 1 if a == d else 3 if a == b or b == d else 6
        focus_rows.append([x, a, b, d, x - d, weight])
    if read("focus.csv") != focus_rows:
        raise ValueError("focus table")
    low = expected["scope"]["survey"]["low"]
    heights = [[c, *(z[0] for z in line), *line[0][1:], *line[-1][1:]]
               for c, line in enumerate(expected["minima"], low)]
    if read("minima.csv") != heights:
        raise ValueError("minimum table")
    seeds = read("seeds.csv")
    if [z[0] for z in seeds] != [z[0] for z in heights]:
        raise ValueError("missing seed")
    for c, x, a, b, d, n, u, v in seeds:
        h, s = x-d, a+b
        if not (x > d >= b >= a > 0 and gcd(x,a,b,d) == 1 and x**3-d**3-a**3-b**3 == c):
            raise ValueError("initial representation")
        if n != h*s or isqrt(n)**2 == n or u*u-n*v*v != 1 or u <= 1 or v <= 0 or v % 2:
            raise ValueError("unit")
        total, diff = u*(x+d) + s*v*(b-a), h*v*(x+d) + u*(b-a)
        left, right = (total+h)//2, (diff-s)//2
        z = (left, right, left-h, right+s)
        if min(z) < 1 or gcd(*z) != 1 or left**3+right**3-(left-h)**3-(right+s)**3 != c:
            raise ValueError("first balanced representation")


if __name__ == "__main__":
    signal.alarm(120)
    resource.setrlimit(resource.RLIMIT_AS, (512 << 20, 512 << 20))
    plan = json.loads(Path(__file__).with_name("plan.json").read_bytes())
    if plan["focus"]["constant"] != 4 or plan["focus"]["gap"] != 2:
        raise ValueError("only c=4, gap=2 supported in focus")
    hits = focus(plan["focus"]["height"])
    rows = survey(plan["survey"])
    expected = {
        "scope": plan,
        "focus": hits,
        "gap_two": [z for z in hits if z[0] - z[3] == 2],
        "survey": rows,
        "minima": minima(rows, plan["survey"]),
        "local": {str(n): local(n) for n in plan["local_moduli"]},
        "examples": examples(plan["examples"]),
        "slices": slices(plan["followup"]),
    }
    name = "cubes.json"
    if sys.argv[1:] == ["--expected"]:
        print(json.dumps({name: expected}))
    else:
        check_tables(expected)
        raw = (Path("generated") / name).read_bytes()
        if json.dumps(json.loads(raw), sort_keys=True) != json.dumps(expected, sort_keys=True):
            raise ValueError("disagreement with independent enumeration")
        print(json.dumps({name: sha256(raw).hexdigest()}))
