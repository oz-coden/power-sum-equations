"""Finite check for Eisenstein fixed-sign sumsets, revision 2.

Run with Python 3.10+ without optimization flags. No dependencies.
For each 1 <= a <= 18, 0 <= b <= a and 0 <= p+q <= a+b+1,
compare the proposed cardinality with direct addition of residue classes.
The adjugate of the matrix with columns (a,-b), (b,a+b), reduced modulo
its determinant M, has kernel exactly the period lattice. Thus adding
the three image vectors and allowing zero enumerates the actual sets.
The printed rows are for modulus 37. This is not a proof for all moduli.
"""

if not __debug__:
    raise RuntimeError("Run without -O so assertions are enabled.")

from math import gcd
from collections import Counter
counts = Counter()
for a in range(1, 19):
    for b in range(a + 1):
        counts['quotients'] += 1
        s = a + b
        M = a * a + a * b + b * b
        U = 2 * a + b
        eta = int((a - b) % 3 == 0)
        T = s - 1 + eta
        moves = [(s, b), (-b, a), (-a, -s)]

        def step(S, sign):
            return S | {((x + sign * u) % M, (y + sign * v) % M) for x, y in S for u, v in moves}

        def D(n):
            return 3 * max(0, n) * (n - 1) // 2 + eta * (n > 0)
        row = [{(0, 0)}]
        for k in range(s + 2):
            if k:
                row = [step(t, -1) for t in row] + [step(row[-1], 1)]
            g = list(map(len, row))
            assert g == g[::-1] and all((2 * y >= x + z for x, y, z in zip(g, g[1:], g[2:])))
            covered = [p for p, n in enumerate(g) if n == M]
            assert [p for p, n in enumerate(g) if n == max(g)] == (covered or sorted({k // 2, (k + 1) // 2}))
            exceptional = b == 0 and a % 3 == 1 and a > 1
            blocked = exceptional and k == 2 * T // 3
            expected = [] if blocked else [p for p in range(k+1) if min(k+p, 2*k-p) >= T]
            assert covered == expected, (a,b,k,covered,expected)
            assert bool(covered) == (k >= (2*T+2)//3 + int(exceptional))
            assert (0 in covered) == (k >= T)
            if 3 * k >= U:
                assert covered == [p for p in range(k + 1) if T - k <= p <= 2 * k - T]
                for p in range(k // 2):
                    assert (g[p] < g[p + 1]) == (k + p < T)
            for p, val in enumerate(g):
                q = k - p
                A = p + 2 * q
                B = 2 * p + q
                v = 1 + 3 * k * (k + 1) // 2 + 3 * p * q
                assert 4*(M-v)==(U-3*k-1)*(U+3*k+1)+3*(b*b+(p-q)**2-1)
                predicted = v if 3 * k < U else M - sum((D(c - A) + D(c - B) for c in [a, s]))
                assert val == predicted, (a, b, p, q, val, predicted)
                counts['cases'] += 1
                if 3 * k == U:
                    counts['boundary'] += 1
                qmin = max(0, T-2*p, (T-p+1)//2) + int(exceptional and 3*p == T)
                assert (val == M) == (q >= qmin), (a, b, p, q)
                if exceptional and p == q == T//3:
                    assert M-val == 3*p
                    counts['exception'] += 1
                if 0 < p < k:
                    assert (g[p] > g[0]) == (k < T)
                    if eta == 0 and 3*k >= U:
                        curvature = -6 + 3*sum(c-k <= p <= 2*k-(U-c) for c in (a,s))
                        assert g[p-1]+g[p+1]-2*g[p] == curvature
                if a > b > 0 and gcd(a, b) == 1 and (eta == 0):
                    assert (val == M) == (q >= max(0, T - 2 * p, (T - p + 1) // 2))
                    counts['corollary'] += 1
            if (a, b) == (4, 3) and k in (3, 4):
                print(k, g, len(set.union(*row)))
print(counts)
assert counts == dict(quotients=189, cases=45882, boundary=762, corollary=19244, exception=5)

# Explicit products of local profiles, independently of the lattice formula.
def full_image(n,m,k):
    image={pow(i,m,n) for i in range(n)}
    row=[{0}]
    for j in range(k):
        row=[{(x-y)%n for x in S for y in image} for S in row]+[{(x+y)%n for x in row[-1] for y in image}]
    return list(map(len,row))
x,y=[full_image(n,30976,17) for n in (727,769)]
assert x[:3]==[454,493,529] and y[:3]==[454,496,535]
z=[i*j for i,j in zip(x,y)]
assert z[0]-2*z[1]+z[2]==75
for n,m in [(9,2),(27,6),(81,18),(8,2),(56,2),(72,2),(49,14)]:
    for k in range(12):
        g=full_image(n,m,k)
        assert all(u+w<=2*v for u,v,w in zip(g,g[1:],g[2:]))
print("Product second difference: 75. All checks passed.")
