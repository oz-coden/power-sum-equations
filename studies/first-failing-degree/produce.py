"""Index-first enumeration, subgroup generators and full-residue bitsets."""

import json
import resource
import signal
from itertools import combinations, product
from math import gcd, isqrt, prod
from pathlib import Path


def prime(n):
    return n >= 2 and all(n % t for t in range(2, isqrt(n) + 1))


def factors(n):
    divisors = []
    for t in range(2, isqrt(n) + 1):
        if n % t == 0:
            divisors.append(t)
            while n % t == 0:
                n //= t
    if n > 1:
        divisors.append(n)
    return divisors


def cases(m):
    for b in range(2, m + 1, 2):
        if m % b:
            continue
        c = b**3 - 3*b*b + b + 3
        for d in range(3, c + b + 1, 2):
            if d*d > c*d + b*b - 2:
                break
            p = b*d + 1
            if gcd(m, p - 1) == b and prime(p):
                yield b, p, p
    for p in factors(m):
        b = gcd(m, p - 1)
        d = (p - 1) // b
        if d < 3 or d % 2 == 0:
            continue
        q = p
        while m % q == 0:
            q *= p
            yield b, p, q


def generator(p, q, b):
    d = (p - 1) // b
    tests = [d // r for r in factors(d)]
    for x in range(2, p):
        h = pow(x, b * (q // p), q)
        if pow(h, d, q) == 1 and all(pow(h, j, q) != 1 for j in tests):
            return h
    raise ValueError("missing subgroup generator")


def covers_two(p, b, h):
    d = (p - 1) // b
    sums, diffs = {1}, {1, p - 1}
    t = 1
    for _ in range(d):
        sums.add(pow(1 + t, d, p))
        if t != 1:
            diffs.add(pow(1 - t, d, p))
        if len(sums) == len(diffs) == b:
            return True
        t = t * h % p
    return False


def rows(n, image, cap=None):
    mask = (1 << n) - 1

    def add(bits, terms):
        if bits == mask:
            return mask
        y = 0
        for u in terms:
            y |= bits << u
        return (y & mask) | (y >> n)

    minus = {(-u) % n for u in image}
    layer = [1]
    out = []
    for k in range(n):
        out.append([s.bit_count() for s in layer])
        if k == cap or (cap is None and min(layer) == mask):
            return out
        layer = [add(layer[0], minus)] + [add(s, image) for s in layer]
    raise ValueError("saturation bound")


def local(b, p, q):
    h = generator(p, q, b)
    if q == p and covers_two(p, b, h):
        return None
    power = 1
    image = {0}
    for _ in range((p - 1) // b):
        image.add(power)
        power = power * h % q
    return rows(q, image)


def combine(degrees, table):
    result = {}
    for m in degrees:
        varying = {}
        for b, p, q in cases(m):
            for k, row in enumerate(table[b, q] or []):
                if k >= 4 and min(row) < max(row):
                    varying.setdefault(k, {}).setdefault(p, {})[q] = row
        for k, groups in varying.items():
            for choices in product(*[[None, *g] for g in groups.values()]):
                active = [(n, g[n]) for n, g in zip(choices, groups.values()) if n]
                if len(active) < 2:
                    continue
                n = prod(x for x, _ in active)
                result[f"{m}/{k}/{n}"] = [prod(row[i] for _, row in active)
                                         for i in range(k + 1)]
    return result


def small(limit):
    varying = {}
    for p in range(3, limit + 1, 2):
        if not prime(p):
            continue
        for d in range(3, p, 2):
            if (p - 1) % d:
                continue
            q = p
            while q <= limit:
                for k, row in enumerate(local((p - 1) // d, p, q) or []):
                    if k >= 4 and min(row) < max(row):
                        varying.setdefault(k, {})[q, d] = row
                q *= p
    pairs = {}
    for k, group in varying.items():
        for (a, d), (b, e) in combinations(sorted(group), 2):
            if a*b < 2281 and gcd(a, b) == 1:
                pairs[f"{k}/{a}/{d}/{b}/{e}"] = [
                    x*y for x, y in zip(group[a, d], group[b, e], strict=True)]
    return {"varying": {f"{k}/{q}/{d}": row for k, g in varying.items()
                        for (q, d), row in g.items()}, "pairs": pairs}


def run(plan):
    degrees = plan["degrees"]
    table = {(b, q): local(b, p, q) for b, p, q in set().union(*(cases(m) for m in degrees))}
    full = {}
    for (b, q), r in sorted(table.items()):
        if r is None:
            full.setdefault(str(b), []).append(q)
    a, b, m, k = plan["control"]
    left, right = [rows(n, {pow(x, m, n) for x in range(n)}, k)[k] for n in (a, b)]
    return {
        "scope": plan, "full": full,
        "profiles": {f"{b}/{q}": r for (b, q), r in table.items() if r is not None},
        "by_degree": {str(m): sorted([b, q] for b, p, q in cases(m)) for m in degrees},
        "products": combine(degrees, table), "small": small(plan["small_factors"]),
        "witnesses": [rows(n, {pow(x, e, n) for x in range(n)}, j)[j]
                      for n, e, j in plan["witnesses"]],
        "control": [x*y for x, y in zip(left, right, strict=True)],
    }


if __name__ == "__main__":
    signal.alarm(240)
    resource.setrlimit(resource.RLIMIT_AS, (512 << 20, 512 << 20))
    config = json.loads(Path(__file__).with_name("plan.json").read_bytes())
    result = run(config)
    Path("generated").mkdir(exist_ok=True)
    with Path("generated/degrees.json").open("x") as out:
        json.dump(result, out, sort_keys=True, separators=(",", ":"))
