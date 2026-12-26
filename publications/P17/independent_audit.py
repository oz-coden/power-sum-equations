#!/usr/bin/env python3
"""Independent exact checks for P17, Sections 1 through 7 (2026-12-26).

Run with Python 3.9+ using only the standard library. No input files are read.
The interval endpoints come from subset inequalities, without the balancing
shift, the paper's table of triples or a grid of shifts. All arithmetic is exact.
At order five, the prime candidates are obtained from cyclic correlations.
The resulting norm of every difference is also verified by a determinant.
"""
from collections import Counter
from functools import lru_cache
from itertools import combinations, combinations_with_replacement, permutations, product
from math import comb, factorial, isqrt, prod


def check(condition, context):
    if not condition:
        raise AssertionError(context)


def prime(n):
    return n >= 2 and all(n % d for d in range(2, isqrt(n) + 1))


def prime_factors(n):
    check(n >= 1, n)
    d = 2
    while d * d <= n:
        if n % d == 0:
            yield d
            while n % d == 0:
                n //= d
        d += 1
    if n > 1:
        yield n


@lru_cache(None)
def subgroup(r, p):
    check(prime(p) and (p - 1) % r == 0, (r, p))
    # For small fields, calculate the complete image of the power map.
    m = (p - 1) // r
    if p <= 20000:
        H = {pow(a, m, p) for a in range(1, p)}
    else:
        check(prime(r), r)
        z = next(v for a in range(2, p) if (v := pow(a, m, p)) != 1)
        H = {pow(z, j, p) for j in range(r)}
    check(len(H) == r and sum(H) % p == 0 and
          all(pow(a, r, p) == 1 for a in H), (p, H))
    return tuple(sorted(H))


def plus(A, B, p):
    return {(a + b) % p for a in A for b in B}


def subset(H, p, h):
    return {sum(xs) % p for xs in combinations(H, h)}


@lru_cache(None)
def ordinary(H, p, i, j):
    # H can be a list with repeated entries. Zero pads each unused slot.
    R = (0,) + H
    A = {sum(xs) % p for xs in combinations_with_replacement(R, i)}
    B = {-sum(xs) % p for xs in combinations_with_replacement(R, j)}
    return plus(A, B, p)


def triples(r, i, j):
    for h in range(2, r - 1):
        for a in range(1, min(i, h - 1) + 1):
            for b in range(1, min(j, r - h - 1) + 1):
                if (h - a) * (r - h - b) <= a * b:
                    yield h, a, b


def count_formula(r, i, j):
    return sum(comb(r, h) * comb(i - a + h - 1, h - 1)
               * comb(j - b + r - h - 1, r - h - 1)
               for h, a, b in triples(r, i, j))


def union_formula(H, p, i, j):
    T = ordinary(H, p, i, j).copy()
    for h, a, b in triples(len(H), i, j):
        T.update(plus(subset(H, p, h), ordinary(H, p, i - a, j - b), p))
    return T


def orbit_size(xs):
    return factorial(len(xs)) // prod(factorial(m) for m in Counter(xs).values())


@lru_cache(None)
def intervals(r, k):
    """Precompute the affine bounds on a shift of every candidate orbit.

    In a feasible class max(x)-min(x) <= k. A stronger necessary condition
    is sum(abs(x-median)) <= k, by minimality of the median. A sum of
    positive parts is the maximum of all subset sums. For a sorted x,
    only the m largest entries matter at each size m. For the negative
    parts take the m smallest. Thus every lower and upper limit is rational.
    """
    data = []
    for tail in combinations_with_replacement(range(k + 1), r - 1):
        xs = (0,) + tail
        if sum(abs(x - xs[r // 2]) for x in xs) > k:
            continue
        # Use a common positive denominator for all the shift bounds.
        den = factorial(r)
        low = [max((-j - sum(xs[:m])) * (den // m) for m in range(1, r + 1))
               for j in range(k + 1)]
        high = [min((i - sum(xs[-m:])) * (den // m) for m in range(1, r + 1))
                for i in range(k + 1)]
        data.append((xs, orbit_size(xs), low, high))
    return data


@lru_cache(None)
def classes(r, i, j):
    """Return the cardinality of O and all permutation orbits of D."""
    den = factorial(r)
    size_O = 0
    D = []
    for xs, weight, low, high in intervals(r, i + j):
        if low[j] > high[i]:
            continue
        if -((-low[j]) // den) <= high[i] // den:
            size_O += weight
        else:
            D.append((xs, weight))
    return size_O, D


def orbit_values(xs, H, p):
    """Enumerate every assignment of a multiset, leaving its mode to last."""
    order = sorted(Counter(xs).items(), key=lambda pair: pair[1])
    baseline = order[-1][0]  # subtracting a constant preserves the value
    def visit(level, unused, partial):
        if level == len(order) - 1:
            yield partial % p
            return
        x, size = order[level]
        for chosen in combinations(unused, size):
            rest = tuple(index for index in unused if index not in chosen)
            yield from visit(level + 1, rest,
                             partial + (x - baseline) * sum(H[t] for t in chosen))
    yield from visit(0, tuple(range(len(H))), 0)


def compare_sets(H, p, i, j):
    check(sum(H) % p == 0, (H, p))
    r = len(H)
    size_O, D = classes(r, i, j)
    S = ordinary(H, p, i, j)
    T = S.copy()
    for xs, weight in D:
        values = list(orbit_values(xs, H, p))
        check(len(values) == weight, (H, p, xs, weight))
        T.update(values)
    W = sum(weight for xs, weight in D)
    check(W == count_formula(r, i, j), (r, i, j, W))
    check(T == union_formula(H, p, i, j), (H, p, i, j, len(T)))
    if prime(r) and r >= 5 and (p - 1) % r == 0 and H == subgroup(r, p):
        q = (r - 1) // 2
        if p * (r - 1)**q > (2 * r * (i + j)**2)**q:
            check(len(S) == size_O and len(T) == size_O + W, (r, p, i, j))
    return len(S), len(T), len(T - S), W, size_O


def lattice_checks():
    n = total = 0
    for r in range(2, 9):
        first = None
        for k in range(11):
            observed = 0
            for i in range(k + 1):
                j = k - i
                O, D = classes(r, i, j)
                W = sum(weight for xs, weight in D)
                check(W == count_formula(r, i, j), (r, i, j, W))
                check(bool(W) == (r >= 4 and i*j > 0 and (i+1)*(j+1) >= r),
                      (r, i, j))
                if W and first is None:
                    first = k
                if first == k:
                    check(all((a, b) == (i, j) for h, a, b in triples(r, i, j)),
                          (r, i, j))
                if r == 5:
                    check(W == 5 * i * j * (k - 2), (i, j, W))
                if (i, j) == (1, 0):
                    check(O == r + 1, (r, O))
                n += 1
                observed += W
            target = sum(comb(r, h) * comb(k - a - b + r - 1, r - 1)
                         for h, a, b in triples(r, r, r) if k >= a + b)
            check(observed == target, (r, k, observed, target))
            if r == 5:
                check(observed == 20 * comb(k + 1, 4), (k, observed))
            total += 1
        check(first == (isqrt(4*r - 1) - 1 if r >= 4 else None), (r, first))
    print(f'Lattice counts and threshold: {n} cases (2 <= r <= 8, i+j <= 10)')
    print(f'Degree totals: {total} cases')


def norm5(f):
    """Group the conjugates into two complex-conjugate pairs.

    For a primitive fifth root z, put u = z + 1/z. Since u^2 + u - 1 = 0,
    z^2 + z^(-2) = -1-u. Thus |F(z)|^2 = (c0-c2) + (c1-c2)*u, where
    c_t = sum_s f_s*f_(s+t). Its two real conjugates have product N(F).
    """
    c0, c1, c2 = [sum(f[s]*f[(s+t) % 5] for s in range(5)) for t in range(3)]
    a, b = c0 - c2, c1 - c2
    result = a*a - a*b - b*b
    check(result > 0 and result == det5(f), (f, result))
    return result


def det5(f):
    """Determinant of multiplication by F modulo X^4+X^3+X^2+X+1."""
    # X^5 = 1 in this quotient. Each shifted column has its X^4
    # coefficient subtracted from all four surviving coefficients.
    matrix = [[f[(i-j) % 5] - f[(4-j) % 5] for j in range(4)] for i in range(4)]
    result = 0
    for perm in permutations(range(4)):
        inversions = sum(perm[a] > perm[b] for a, b in combinations(range(4), 2))
        result += (-1)**inversions * prod(matrix[i][perm[i]] for i in range(4))
    return result


def exception_check():
    # A representative with the last coordinate zero is unique.
    def standard(v):
        return tuple(x - v[-1] for x in v)
    def sub(a, b):
        return tuple(x - y for x, y in zip(a, b))
    E = [tuple(int(t == s) for t in range(5)) for s in range(5)]
    R = E + [(0,)*5]
    O = {standard(sub(sub(a, b), c)) for a, b, c in product(R, repeat=3)}
    D = {standard(tuple(x+y for x, y in zip(u, v))) for u, v in combinations(E, 2)}
    size_O, orbits = classes(5, 1, 2)
    check(len(O) == size_O and D.isdisjoint(O), (len(O), size_O))
    check(D == {standard(x) for xs, _ in orbits for x in permutations(xs)}, D)
    pair_diffs = [sub(a, b) for a, b in combinations(D, 2)]
    mixed_diffs = [sub(a, b) for a in D for b in O]
    pair_norms = Counter(norm5(f) for f in pair_diffs)
    mixed_norms = Counter(norm5(f) for f in mixed_diffs)
    all_norms = set(pair_norms) | set(mixed_norms)
    check(0 not in all_norms, all_norms)
    candidates = {p for N in all_norms for p in prime_factors(N) if p % 5 == 1}
    max_quad = max(5*sum(x*x for x in f) - sum(f)**2 for f in mixed_diffs)
    check(max_quad == 46 and max(mixed_norms) <= 46**2 // 16, max_quad)
    print(f'Order five: |O|={len(O)}, |D|={len(D)}, D-O pairs={len(mixed_diffs)}, '
          f'D-D pairs={len(pair_diffs)}, max quadratic form={max_quad}')
    print('Norm multiplicities D-O:', sorted(mixed_norms.items()))
    print('Norm multiplicities D-D:', sorted(pair_norms.items()))
    print('Eligible prime factors of all norms (also verified by determinant):', sorted(candidates))
    return candidates


# Transcription of the paper's finite table. None indicates an empty test.
TABLE = {
    11: ((1,3,4,5,9), {4:(0,0,4), 8:(0,3,5)}),
    31: ((1,2,4,8,16), {13:(4,1,16), 19:(1,4,16)}),
    41: ((1,10,16,18,37), {7:(10,1,16), 35:(1,18,18)}),
    61: ((1,9,20,34,58), {18:(0,9,9), 44:(34,20,58)}),
    71: ((1,5,25,54,57), {9:(1,5,5), 63:None}),
    101: ((1,36,84,87,95), {23:None, 79:(95,87,87)}),
    131: ((1,53,58,61,89), {12:None, 120:(58,89,89)})
}


def order_five(candidates):
    check(candidates == set(TABLE) ==
          {p for p in range(2, 46**2 // 16 + 1) if p % 5 == 1 and prime(p)}, candidates)
    check_count = 0
    for p in range(6, 10001, 5):
        if not prime(p):
            continue
        H = subgroup(5, p)
        R = (0,) + H
        roots = [g for g in range(p) if (g*g-g-1) % p == 0]
        cosets = [{-g*h % p for h in H} for g in roots]
        B = subset(H, p, 2)
        check(len(roots) == 2 and len(B) == 10 and B == cosets[0] | cosets[1], p)
        S = ordinary(H, p, 1, 2)
        G = len(B - S)
        check(G == (0 if p in (11,31,41,61) else 5 if p in (71,101,131) else 10), p)
        check(G == len(subset(H, p, 3) - ordinary(H, p, 2, 1)), p)
        if p in TABLE:
            group, witnesses = TABLE[p]
            check(H == group and set(roots) == witnesses.keys(), (p, H, roots))
            counts = []
            for g in roots:
                solutions = {(a,b,c) for a,b,c in product(R, repeat=3)
                             if (g+a-b-c) % p == 0}
                counts.append(len(solutions))
                w = witnesses[g]
                check(w in solutions if w is not None else not solutions, (p, g, w))
            print(f'p={p:3d} roots={roots}, ordered witness counts={counts}, G={G}')
        check_count += 1
    check(check_count == 306, check_count)
    print(f'Checked cosets and G in both directions at {check_count} primes through 10000')


def examples():
    for p, missing in [(61,0), (151,10)]:
        H = subgroup(5, p)
        B = subset(H, p, 2)
        size_S, size_T, G, W, _ = compare_sets(H, p, 1, 2)
        check(len(B - ordinary(H, p, 1, 2)) == G == missing and W == 10, p)
        if p == 151:
            check((size_S, size_T) == (96, 106) and
                  [g for g in range(p) if (g*g-g-1) % p == 0] == [28,124], p)
        print(f'p={p}, new pairs={missing}, gap={sorted(B - ordinary(H, p, 1, 2))}')
    p = 1091
    H = subgroup(5, p)
    check((p-1)//5 == 218 and H == (1,93,290,786,1012), H)
    check([g for g in range(p) if (g*g-g-1) % p == 0] == [212,880], p)
    missing = set(range(p)) - ordinary(H, p, 2, 6)
    check(missing == {72,150,151,858,951} == {72*h % p for h in H}, missing)
    check((93+786+212) % p == 0 and (93+786+786-1-290-290-1012) % p == 72, p)
    S = ordinary(H, p, 2, 6)
    for g in (212,880):
        U = plus({-g*h % p for h in H}, ordinary(H, p, 1, 4), p)
        V = plus({g*h % p for h in H}, ordinary(H, p, 0, 5), p)
        check(U - S == (missing if g == 212 else set()) and not (V - S), g)
    print(f'p={p}, missing from S(2,6)={sorted(missing)}')
    p = 337
    H = subgroup(7, p)
    check((p-1)//7 == 48 and set(H) == {1,64,52,295,8,175,79}, H)
    S = ordinary(H, p, 1, 3)
    missing = set(range(p)) - S
    check(missing == {23,45,124,132,184,185,318} == {23*h % p for h in H}, missing)
    check(subset(H,p,2) <= S and subset(H,p,3) - S == missing and
          (1+64+295) % p == 23, p)
    print(f'p={p}, missing from S(1,3)={sorted(missing)}')


def set_checks():
    grid = [(3,13),(5,151),(5,1091),(7,337),(7,379),
            (11,3389),(11,8009),(13,14717)]
    for r, p in grid:
        H = subgroup(r, p)
        for i, j in product(range(5), repeat=2):
            compare_sets(H,p,i,j)
    print(f'Field set identities: {len(grid)*25} comparisons')
    n = 0
    # All unordered zero-sum lists of lengths 2 to 6 in Z/4Z, including repeats.
    for r in range(2, 7):
        for H in combinations_with_replacement(range(4), r):
            if sum(H) % 4 == 0:
                for i, j in product(range(4), repeat=2):
                    compare_sets(H,4,i,j)
                    n += 1
    print(f'Z/4Z set identities: {n} comparisons')
    rows = [(5,2,6,1091,5,360), (5,2,6,10000121,360,360),
            (7,1,3,337,7,56), (7,1,3,9999991,56,56),
            (11,2,3,9999991,495,495), (13,3,3,9999991,1430,1430)]
    print('r i j p |S| |T| G W |O|')
    # Two more large-prime examples are included in the verifier's output.
    rows += [(5,1,2,10000121,10,10), (7,2,2,9999991,70,70)]
    for r,i,j,p,G,W in rows:
        result = compare_sets(subgroup(r,p),p,i,j)
        check(result[2:4] == (G,W), (r,i,j,p,result))
        print(r,i,j,p,*result)


if __name__ == '__main__':
    order_five(exception_check())
    examples()
    lattice_checks()
    set_checks()
    print('PASS')
