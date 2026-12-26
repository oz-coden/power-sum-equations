"""Finite checks for Fixed gaps in a signed four-cube equation (Python 3.12)."""
from collections import Counter
from csv import reader
from math import gcd, isqrt
from pathlib import Path

if not __debug__:
    raise RuntimeError("Assertions must be enabled")
LIMIT = 60000
CAP = 8000000


def local(h, c):
    r = (c+4) % 9 - 4
    lo, hi = [(-2, 2), (-4, 3), (-3, 4)][h % 3]
    return lo <= r <= hi and (h % 7 != 0 or c % 7 not in (3, 4))


def small_checks():
    # Direct images, with no test on h or c during construction.
    N = 63
    cubes = {t**3 % N for t in range(N)}
    sums = {(a+b) % N for a in cubes for b in cubes}
    for h in range(N):
        got = {((d+h)**3-d**3-s) % N for d in range(N) for s in sums}
        assert got == {c for c in range(N) if local(h, c)}
    print("Modulus 63: 3969 pairs checked")
    # Fixed-base local test, necessary direction at lcm(8,9).
    got = {a for a in range(72) if any((a**3+b**3+2-6*z*z) % 72 == 0
           for b in range(72) for z in range(72))}
    assert got == set(range(5, 72, 6))
    small = [(x,d,a,b) for x in range(35) for d in range(x)
             for b in range(d+1) for a in range(b+1)
             if x**3-a**3-b**3-d**3 == 4]
    assert small == [(34,29,14,23)]
    print("Height <= 34 (x,d,a,b):", small)
    h, s, A, B = 5, 37, 63, 9
    U, V = 9249, 680
    assert U*U-h*s*V*V == 1
    R, S = U*A+s*V*B, h*V*A+U*B
    x, d, a, b = (R+h)//2, (R-h)//2, (s-S)//2, (s+S)//2
    assert (x,-a,d,b) == (404566,148702,404561,148739)
    assert x**3-a**3-b**3-d**3 == 4
    print("Pell step (x,-a,d,b):", (x,-a,d,b))


def factors(v):
    assert v > 0
    p = 2
    while p*p <= v:
        e = 0
        while v % p == 0:
            v //= p
            e += 1
        if e:
            yield p, e
        p = 3 if p == 2 else p+2
    if v > 1:
        yield v, 1


def possible(n):
    if n % 6 != 5 or any(p % 12 not in (1,11) for p,e in factors(n)):
        return False
    return all(p % 4 != 3 or e % 2 == 0
               for k in (n+1,(n*n-n+1)//3) for p,e in factors(k))


def square(v):
    return isqrt(v)**2 == v


def two_squares(k):
    return any(square(k-u*u) for u in range(isqrt(k//2)+1))


def other_test(n):
    return (n % 6 == 5 and two_squares(n+1) and two_squares((n*n-n+1)//3)
            and any((u*u-3) % n == 0 for u in range(n)))


def row(n,m,z):
    a,b = n-m,n+m
    assert 0 <= a <= b < z
    assert (z+1)**3-a**3-b**3-(z-1)**3 == 4
    return (z+1,n,m,a,b,z)


def by_roots(n):
    K = (n**3+1)//3
    low, high = isqrt(K-1)+1, isqrt(K+n*(n-1)**2)
    for r in range(n):
        if (3*r*r-1) % n:
            continue
        for z in range(low+(r-low) % n,high+1,n):
            m2, rem = divmod(z*z-K,n)
            assert rem == 0
            if square(m2):
                yield row(n,isqrt(m2),z)


def by_cubes():
    # Independent of the factor tests and the roots modulo n.
    # Only the necessary congruences on a,b modulo 6 are used.
    for a in range(5,LIMIT+1,6):
        t = a**3+2
        for b in range(a,2*LIMIT-a+1,6):
            w = t+b**3
            z = isqrt(w//6)
            if 6*z*z == w and b < z:
                yield row((a+b)//2,(b-a)//2,z)


def main():
    small_checks()
    allowed = [n for n in range(1,LIMIT+1) if possible(n)]
    assert allowed == [n for n in range(1,LIMIT+1) if other_test(n)]
    assert len(allowed) == 100 and all(n % 36 == 35 for n in allowed)
    points = sorted(pt for n in allowed for pt in by_roots(n))
    with Path(__file__).with_name("points.csv").open() as f:
        table = reader(f)
        assert next(table) == ['H','n','m','a','b','z']
        assert points == [tuple(map(int,r)) for r in table]
    assert points == sorted(by_cubes())
    counts = Counter(r[1] for r in points)
    assert Counter(counts[n] for n in allowed) == {0:86,1:13,2:1}
    assert counts[45287] == 2
    n = 359
    K = (n**3+1)//3
    roots = [r for r in range(n) if (3*r*r-1) % n == 0]
    assert roots == [174,185]
    assert sum((3*z*z-1) % n == 0 for z in
               range(isqrt(K-1)+1, isqrt(K+n*(n-1)**2)+1)) == 22
    assert 71 in allowed and counts[71] == 0
    assert 2802**2-71*330**2 == (71**3+1)//3
    assert 60001**3+1 > 3*(CAP-1)**2
    assert len(points) == 15 and sum(p[0]<=CAP for p in points) == 13
    assert [pt[0] for pt in points[:2]] == [4483,634213]
    labels = set()
    for H,n,m,a,b,z in points:
        K = (n**3+1)//3
        g = gcd(z,m)
        L = K//(g*g)
        r = z//g * pow(m//g,-1,L) % L
        assert (r*r-n) % L == 0 and (n,g,r) not in labels
        labels.add((n,g,r))
        bound = 1
        for p,e in factors(K):
            if p % 4 == 1:
                bound *= e+1
        assert counts[n] <= bound
    print("Half-sums <= 60000: 100 locally soluble, 86 empty, 13 single, 1 double")
    print("All heights in this range:", [r[0] for r in points])
    print("Gap two, c=4, height <= 8000000: 13")
    print("All finite checks passed.")


if __name__ == "__main__":
    main()
