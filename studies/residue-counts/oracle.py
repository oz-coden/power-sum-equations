"""Independent checks in the original ring. No CRT or local convolution tables."""

import json
import resource
import signal
import sys
from hashlib import sha256
from itertools import product
from math import gcd
from pathlib import Path


def enumerate_rows(n, m, k, mode):
    powers = [x**m % n for x in range(n)]
    if mode == "R":
        powers = sorted(set(powers))
    rows = [[0] * n for _ in range(k + 1)]
    for xs in product(range(len(powers)), repeat=k):
        if mode == "primitive" and gcd(n, *xs) != 1:
            continue
        terms = [powers[x] for x in xs]
        value = -sum(terms)
        for p, row in enumerate(rows):
            if mode != "off" or set(xs[:p]).isdisjoint(xs[p:]):
                row[value % n] += 1
            if p < k:
                value += 2 * terms[p]
    return rows


def packed_rows(n, m, k, mode):
    # Evaluate at Q > total mass. Reduction mod Q^n-1 folds exponents mod n.
    powers = [x**m % n for x in range(n)]
    if mode == "R":
        powers = set(powers)
    bits = (len(powers) ** k).bit_length()
    mask = (1 << bits) - 1
    ring = (1 << (n * bits)) - 1
    pos = sum(1 << (x * bits) for x in powers)
    neg = sum(1 << ((-x % n) * bits) for x in powers)
    rows = []
    for p in range(k + 1):
        word = pow(pos, p, ring) * pow(neg, k - p, ring) % ring
        rows.append([(word >> (bits * c)) & mask for c in range(n)])
    return rows


def tie(n, m, mode, delta):
    """Local criteria for equality with the balanced split."""
    if not delta or not m or m % 2:
        return True
    for prime in range(2, n + 1):
        if n % prime:
            continue
        a = 0
        while n % prime == 0:
            n //= prime
            a += 1
        if prime == 2:
            if m == 2:
                if a <= 2:
                    continue
                if (mode == "R" and a != 4) or delta % 4:
                    return False
            else:
                s = 2
                while m % (2 ** (s - 1)) == 0:
                    s += 1
                if a <= s or (m == 4 and a == 5):
                    continue
                if mode == "R" or delta % (2**s):
                    return False
        else:
            g = gcd(m, prime - 1)
            h = (prime - 1) // g
            if h % 2 == 0:
                continue
            if mode == "R":
                if h != 1 or m % (prime ** (a - 1)):
                    return False
            elif g != 2 or delta % 2 or (a > 1 and m % prime == 0):
                return False
    return True


def check(n, m, k, mode, rows):
    mass = (n if mode == "B" else len({x**m % n for x in range(n)})) ** k
    center = rows[k // 2]
    for p, row in enumerate(rows):
        if sum(row) != mass or sum(x * x for x in row) != sum(x * x for x in center):
            raise ValueError(("mass or energy", n, m, k, mode, p))
        if k % 2:
            continue
        equal = tie(n, m, mode, abs(p - k // 2))
        if (any(row == center[i:] + center[:i] for i in range(n))) != equal:
            raise ValueError(("translation", n, m, k, mode, p))
        for stat in (max, lambda v: sum(x**3 for x in v), lambda v: sum(x**4 for x in v)):
            if stat(row) > stat(center) or (stat(row) == stat(center)) != equal:
                raise ValueError(("extremum", n, m, k, mode, p))
        if max(center) != center[0]:
            raise ValueError("balanced maximum")


def expected(plan):
    result = {}
    for n, m, k in plan["examples"] + plan["confirmation"]:
        for mode in ("B", "R"):
            compute = enumerate_rows if n**k <= 100000 else packed_rows
            rows = compute(n, m, k, mode)
            check(n, m, k, mode, rows)
            result[f"{mode}/{n}/{m}/{k}"] = rows
    for n, m, k in plan["restrictions"]:
        for mode in ("primitive", "off"):
            result[f"{mode}/{n}/{m}/{k}"] = enumerate_rows(n, m, k, mode)
    return result


if __name__ == "__main__":
    signal.alarm(120)
    resource.setrlimit(resource.RLIMIT_AS, (512 << 20, 512 << 20))
    values = expected(json.loads(Path(__file__).with_name("plan.json").read_bytes()))
    name = "counts.json"
    if sys.argv[1:] == ["--expected"]:
        print(json.dumps({name: values}))
    else:
        raw = (Path("generated") / name).read_bytes()
        if json.dumps(json.loads(raw), sort_keys=True) != json.dumps(values, sort_keys=True):
            raise ValueError("counts differ from independent enumeration or polynomial evaluation")
        print(json.dumps({name: sha256(raw).hexdigest()}))
