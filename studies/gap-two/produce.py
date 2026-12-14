"""Enumerate admissible half-sums by valuations, then recover z from its residues."""

import json
import resource
import signal
from math import gcd, isqrt
from pathlib import Path


def factors(value):
    p = 2
    while p * p <= value:
        if value % p == 0:
            e = 0
            while value % p == 0:
                value //= p
                e += 1
            yield p, e
        p = 3 if p == 2 else p + 2
    if value > 1:
        yield value, 1


def admissible(n):
    if n % 3 != 2 or n % 2 == 0:
        return False
    if any(p % 12 not in (1, 11) for p, _ in factors(n)):
        return False
    return all(p % 4 != 3 or e % 2 == 0
               for t in (n + 1, (n*n - n + 1)//3) for p, e in factors(t))


def recover(n):
    k = (n**3 + 1)//3
    lo, hi = isqrt(k - 1) + 1, isqrt(k + n*(n-1)**2)
    for r in range(n):
        if (3*r*r - 1) % n:
            continue
        for z in range(lo + (r-lo) % n, hi + 1, n):
            m2, rem = divmod(z*z - k, n)
            m = isqrt(m2)
            if rem == 0 and m*m == m2 and n + m < z:
                yield [n - m, n + m, z]


def projection(q):
    image = {(6*z*z - b**3 - 2) % q for z in range(q) for b in range(q)}
    return [a for a in range(q) if a**3 % q in image]


def run(plan):
    allowed = [n for n in range(1, plan["max_n"] + 1) if admissible(n)]
    points = sorted(pt for n in allowed for pt in recover(n))
    seen = set()
    for a, b, z in points:
        n, m = (b+a)//2, (b-a)//2
        g = gcd(z, m)
        length = (n**3 + 1)//(3*g*g)
        r = (z//g)*pow(m//g, -1, length) % length
        if (r*r-n) % length or (n, g, r) in seen:
            raise ValueError("invalid or repeated norm class")
        seen.add((n, g, r))
    return {"scope": plan, "points": points, "local_n": allowed,
            "counts": [sum(z+1 <= h for a, b, z in points) for h in plan["heights"]],
            "local_a": {str(q): projection(q) for q in plan["local_moduli"]}}


if __name__ == "__main__":
    signal.alarm(120)
    resource.setrlimit(resource.RLIMIT_AS, (512 << 20, 512 << 20))
    config = json.loads(Path(__file__).with_name("plan.json").read_bytes())
    result = run(config)
    Path("generated").mkdir(exist_ok=True)
    with Path("generated/points.json").open("x") as out:
        json.dump(result, out, sort_keys=True)
