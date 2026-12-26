"""Recompute the signed power residue thresholds using Python 3.12."""
from math import gcd, isqrt, prod
import itertools
if not __debug__:
    raise RuntimeError('Run without -O')
limit = 36 ** 4 + 1
sieve = bytearray([1]) * (limit + 1)
for n in range(2, isqrt(limit) + 1):
    if sieve[n]:
        sieve[n * n::n] = bytes((limit - n * n) // n + 1)

def rows(q, H):
    """Bit i signifies residue i. The zero term is always available."""
    mask = (1 << q) - 1

    def add(x):
        y = x
        for h in H:
            y |= x << h & mask | x >> q - h
            if y == mask:
                break
        return y
    layer = [1]
    minus = [q - h for h in H]
    for k in range(q):
        yield [x.bit_count() for x in layer]
        if all((x == mask for x in layer)):
            return
        left = layer[0]
        for i in minus:
            left |= layer[0] << i & mask | layer[0] >> q - i
        layer = [left] + [add(x) for x in layer]
    raise ValueError(q)

def bad(v):
    return any((a + c > 2 * b for a, b, c in zip(v, v[1:], v[2:])))

def image(q, m, d):
    H = {pow(i, m, q) for i in range(1, q) if gcd(q, i) == 1}
    assert len(H) == d
    return H

# Survey all relevant prime powers for the minimum modulus.
seen = set()
fails = []
three = 0
small = {}
for p in range(3, 7670, 2):
    if not sieve[p]:
        continue
    q = p
    while q <= 7669:
        for d in range(3, p, 2):
            if (p - 1) % d:
                continue
            m = (q - q // p) // d
            R = list(rows(q, image(q, m, d)))
            if d == 3:
                three += 1
                assert not any(map(bad, R))
            else:
                key = f'{q}/{m}'
                seen.add(key)
            for k, v in enumerate(R):
                if bad(v):
                    fails.append((q, m, k, v))
                if k >= 4 and min(v) != max(v) and (q <= 73):
                    small[q, d, k] = v
        q *= p
assert len(seen) == 3731 and three == 492
print('minimum modulus', len(seen), three, sorted(fails)[:5], flush=True)
assert min(fails)[:3] == (2281, 120, 4)
assert min((t[0] for t in fails if min(t[3]) < t[3][0])) == 7669
assert min((q for q, d, k in small)) == 31
pairs = 0
for (q, d, k), (r, e, l) in itertools.combinations(small, 2):
    if k == l and gcd(q, r) == 1 and (q * r < 2281):
        assert not bad([a * b for a, b in zip(small[q, d, k], small[r, e, l])])
        pairs += 1
assert pairs == 14

# For each fixed degree, first test the local rows, then all compatible products.
cases = {}
mult = {}
cache = {}
fail = set()
for m in range(2, 37, 2):
    C = []
    active = {}
    for p in range(3, m ** 4 + 2, 2):
        if not sieve[p]:
            continue
        b = gcd(m, p - 1)
        d = (p - 1) // b
        if d < 3 or d % 2 == 0:
            continue
        q = p
        while True:
            if q > p or (p - 2) ** 2 <= (b * b - 1) * (p - 2 + (d - 1) * (d - 2)):
                C.append([b, q])
                if (b, q) not in cache:
                    H = set()
                    s = {1}
                    t = {1, q - 1}
                    if p == q:
                        for i in range(1, p):
                            x = pow(i, m, p)
                            if x in H:
                                continue
                            H.add(x)
                            s.add(pow(1 + x, d, p))
                            if x != 1:
                                z = pow(1 - x, d, p)
                                t.update([z, p - z])
                            if len(s) == len(t) == b:
                                break
                    if len(s) == len(t) == b and p == q:
                        R = [[1], [d + 1] * 2, [q] * 3]
                    else:
                        R = list(rows(q, image(q, m, d)))
                    cache[b, q] = R
                R = cache[b, q]
                if m >= 12:
                    cases[b, q] = len(R)
                for k, v in enumerate(R):
                    if bad(v):
                        fail.add((m, q, k))
                    if k >= 4 and len(set(v)) > 1:
                        active.setdefault(k, []).append((q, v))
            if m % q:
                break
            q *= p
    for k, L in active.items():
        for n in range(2, len(L) + 1):
            for group in itertools.combinations(L, n):
                if any((gcd(a[0], b[0]) > 1 for a, b in itertools.combinations(group, 2))):
                    continue
                v = [prod(x) for x in zip(*(a[1] for a in group))]
                assert not bad(v)
                mult[f'{m}/{k}/{prod((a[0] for a in group))}'] = v
    print('degree and candidate count', m, len(C), flush=True)
assert fail == {(36, 7669, 2)}
print('degree', len(cases), sum(cases.values()), len(mult), fail)
assert (len(cases), sum(cases.values()), len(mult)) == (22247, 67297, 55)
assert sum((len(row) - 2 for row in mult.values())) == 177
assert all(((q, m, k) != (2281, 120, 4) or v == [2053, 2262, 2243, 2262, 2053] for q, m, k, v in fails))

# Independently enumerate the two-term witness and check examples.
p = 7669
R = {pow(x, 36, p) for x in range(p)}
S = {(x + y) % p for x in R for y in R}
W = {(x - y) % p for x in R for y in R}
assert (len(S), len(W), len(S & W), len(S | W)) == (7456, 7243, 7030, 7669)
assert 25 in S - W and 32 in W - S
assert {pow(t, 213, p) for t in W - S} == {5027}
assert {pow(t, 213, p) for t in S - W} == {1019, 6650}
assert (21 ** 36 + 294 ** 36) % p == 25 and (6 ** 36 - 133 ** 36) % p == 32
for n, deg, target in [(2281, 120, [2053, 2262, 2243, 2262, 2053]), (29, 36, [22, 29, 22]), (15338, 36, [14912, 14486, 14912])]:
    H = {pow(i, deg, n) for i in range(n)}
    assert list(rows(n, H))[len(target) - 1] == target
for n in range(2, 101):
    for m in range(1, 11):
        H = {pow(i, m, n) for i in range(n)}
        assert not any(map(bad, rows(n, H)))
print('Direct witnesses and small rings passed')
