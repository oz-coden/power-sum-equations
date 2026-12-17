"""Check every positive witness and the exceptional prime powers for m <= 48."""
from collections import Counter
from math import gcd, isqrt
from pathlib import Path
import sys


def prime(p):
    return p >= 2 and all(p % i for i in range(2, isqrt(p) + 1))


def sizes(A, q):
    return [len({(x + sign*y) % q for x in A for y in A}) for sign in (1, -1)]


def rows(name):
    return [tuple(map(int, line.split())) for line in Path(name).read_text().splitlines()]


if not __debug__:
    raise RuntimeError("Assertions required")
hits, low = map(rows, sys.argv[1:])
assert hits and len({(p, b) for p, b, *_ in hits}) == len(hits)
for p, b, d, a, c in hits + low:
    assert prime(p) and b*d == p-1 and d % 2 and a > c
    H = set()
    for i in range(1, p):
        H.add(pow(i, b, p))
        if len(H) == d:
            break
    assert len(H) == d
    assert len({pow(1+x, d, p) for x in H} | {1}) == a
    assert len({pow(1-x, d, p) for x in H if x != 1} | {1, p-1}) == c
    if b <= 102:
        assert sizes(H | {0}, p) == [1+d*a, 1+d*c]
for m in range(2, 49, 2):
    for l in range(3, m+1, 2):
        if m % l or not prime(l):
            continue
        q = l
        while m % q == 0:
            q *= l
            u, v = sizes({pow(x, m, q) for x in range(q)}, q)
            assert u <= v
pairs = [(m, p) for m in range(1, 49) for p, b, *_ in low if gcd(m, p-1) == b]
assert pairs == [(36, 7669), (40, 10601), (48, 16273)]
for limit in (1000000, 3000000):
    data = [r for r in hits if r[0] <= limit]
    print(limit, len(data), Counter((b-a, b-c) for p, b, d, a, c in data))
    print([b for b, n in Counter(r[1] for r in data).items() if n > 1])
