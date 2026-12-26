#!/usr/bin/env python3
"""Finite checks for Common shifts in signed sumsets. Python 3.12, stdlib only."""
from collections import Counter
from itertools import combinations, combinations_with_replacement
from math import comb, factorial, isqrt, prod


def require(condition, context):
    if not condition:
        raise ValueError(context)


def prime(n):
    return n >= 2 and all(n % a for a in range(2, isqrt(n) + 1))


def subgroup(p, r):
    require(prime(p) and prime(r) and (p-1) % r == 0, (p, r))
    z = next(y for x in range(2, p) if (y := pow(x, (p-1)//r, p)) != 1)
    H = tuple(pow(z, a, p) for a in range(r))
    require(len(set(H)) == r and sum(H) % p == 0, H)
    return H


def triples(r, i, j):
    for h in range(2, r-1):
        for a in range(1, min(h, i+1)):
            for b in range(1, min(r-h, j+1)):
                if (h-a)*(r-h-b) <= a*b:
                    yield h, a, b


def W(r, i, j):
    return sum(comb(r, h)*comb(i-a+h-1, h-1)*comb(j-b+r-h-1, r-h-1)
               for h, a, b in triples(r, i, j))


def sorted_vectors(r, i, j):
    # Fix the minimum coordinate at 0. Permutations restore labelled vectors.
    # The balanced shift has numerator d and denominator r.
    gaps = 0
    for tail in combinations_with_replacement(range(i+j+1), r-1):
        x = (0,)+tail
        d = i-j-sum(x)
        if sum(max(0, r*a+d) for a in x) > r*i:
            continue
        if any(sum(max(a+t, 0) for a in x) <= i and
               sum(max(-a-t, 0) for a in x) <= j for t in range(-j, 1)):
            continue
        gaps += factorial(r)//prod(factorial(n) for n in Counter(x).values())
    return gaps


def add(p, X, Y):
    return {(x+y) % p for x in X for y in Y}


def ordinary(p, H, i, j):
    if min(i, j) < 0:
        return set()
    out = {0}
    for sign in [1]*i+[-1]*j:
        out |= add(p, out, [sign*h for h in H])
    return out


def subset(p, H, h):
    return {sum(t) % p for t in combinations(H, h)}


def layers(p, H, i, j):
    S = ordinary(p, H, i, j)
    T = S.copy()
    for h, a, b in triples(len(H), i, j):
        T |= add(p, subset(p, H, h), ordinary(p, H, i-a, j-b))
    return S, T


def shifted(p, H, i, j):
    """Direct rational shifts, no subset sums. One bit for each residue."""
    r = len(H)
    mask = (1 << p)-1
    result = 0
    for d in range(r):
        states = {(0, 0): 1}
        for v in H:
            new = {}
            for x in range(-j, i+1):
                u, w = max(r*x+d, 0), max(-r*x-d, 0)
                z = x*v % p
                for (a, b), bit in states.items():
                    if a+u <= r*i and b+w <= r*j:
                        key = (a+u, b+w)
                        rot = ((bit << z) & mask) | (bit >> (p-z))
                        new[key] = new.get(key, 0) | rot
            states = new
        for bit in states.values():
            result |= bit
    return result


def field(r, p, i, j):
    H = subgroup(p, r)
    S, T = layers(p, H, i, j)
    U = shifted(p, H, i, j)
    require(len(T) == U.bit_count() and all((U >> a) & 1 for a in T), (r, p, i, j))
    require(len(T-S) <= W(r, i, j), (p, i, j))
    if (p*p*(r-1)**(r-1) > (2*r*(i+j)**2)**(r-1)):
        require(len(T-S) == W(r, i, j), ('stability', r, p, i, j))
    return H, S, T


def roots(p):
    return [g for g in range(p) if (g*g-g-1) % p == 0]


# Root, witness for -g = a-b-c, or None when -g is absent.
rows = {
    11: [(4, (0, 0, 4)), (8, (0, 3, 5))],
    31: [(13, (4, 1, 16)), (19, (1, 4, 16))],
    41: [(7, (10, 1, 16)), (35, (1, 18, 18))],
    61: [(18, (0, 9, 9)), (44, (34, 20, 58))],
    71: [(9, (1, 5, 5)), (63, None)],
    101: [(23, None), (79, (95, 87, 87))],
    131: [(12, None), (120, (58, 89, 89))],
}


def order_five():
    # Independently enumerate fifth roots and all triples for the table.
    require([p for p in range(2, 133) if p % 5 == 1 and prime(p)] == list(rows), 'primes')
    print('p  H  roots  |S| |T| gain')
    for p, entries in rows.items():
        H, S, T = field(5, p, 1, 2)
        R = {a for a in range(p) if pow(a, 5, p) == 1} | {0}
        require(R == set(H) | {0}, p)
        require(S == {(a-b-c) % p for a in R for b in R for c in R}, p)
        require(roots(p) == [g for g, _ in entries], p)
        for g, w in entries:
            require(((-g) % p in S) == (w is not None), (p, g))
            if w is not None:
                a, b, c = w
                require(set(w) <= R and (a-b-c+g) % p == 0, (p, g, w))
        require(len(T-S) == 5*sum(w is None for g, w in entries), p)
        print(p, sorted(H), roots(p), len(S), len(T), len(T-S))
    count = 0
    for p in range(11, 10001, 10):
        if not prime(p):
            continue
        H = subgroup(p, 5)
        G = roots(p)
        B = subset(p, H, 2)
        require(len(G) == 2 and len(B) == 10 and
                B == {(-g*x) % p for x in H for g in G}, p)
        if p > 132:
            require(not (B & ordinary(p, H, 1, 2)), p)
        count += 1
    require(count == 306, count)
    print('Order five through 10000:', count, 'primes')


def exact_norms():
    # Determinant of multiplication on Z[X]/(1+X+X^2+X^3+X^4).
    from itertools import permutations
    perms = []
    for perm in permutations(range(4)):
        inv = sum(perm[u] > perm[v] for u, v in combinations(range(4), 2))
        perms.append((perm, (-1)**inv))

    def norm(f):
        # Column j is X^j f, first using X^5=1 and then eliminating X^4.
        cols = [[f[(i-j) % 5]-f[4-j] for i in range(4)] for j in range(4)]
        return abs(sum(s*prod(cols[j][q[j]] for j in range(4)) for q, s in perms))

    vals = set()
    for u, v in combinations(range(5), 2):
        for a in range(6):  # 5 denotes the zero summand
            for b, c in combinations_with_replacement(range(6), 2):
                f = [(u == k)+(v == k)-(a == k)+(b == k)+(c == k) for k in range(5)]
                vals.add(norm(f))
    require(vals == {1, 11, 16, 31, 41, 61, 71, 81, 101, 131}, vals)
    require([p for p in range(2, max(vals)+1)
             if prime(p) and p % 5 == 1 and any(n % p == 0 for n in vals)] == list(rows),
            'norm exceptions')
    print('Pair versus ordinary representation, absolute norms:', sorted(vals))



def examples():
    H, S, T = field(5, 151, 1, 2)
    require((len(S), len(T)) == (96, 106) and roots(151) == [28, 124], 151)
    H, S, T = field(5, 1091, 2, 6)
    require(set(H) == {1, 93, 290, 786, 1012} and roots(1091) == [212, 880], H)
    require(len(T) == 1091 and T-S == {72, 150, 151, 858, 951}, 1091)
    require((93+786+786-1-290-290-1012) % 1091 == 72, 72)
    for g in roots(1091):
        U = add(1091, {-g*h for h in H}, ordinary(1091, H, 1, 4))
        V = add(1091, {g*h for h in H}, ordinary(1091, H, 0, 5))
        require(U-S == (T-S if g == 212 else set()) and not V-S, g)
    H, S, T = field(7, 337, 1, 3)
    require(H == (1, 64, 52, 295, 8, 175, 79), H)
    require(len(T) == 337 and T-S == {23, 45, 124, 132, 184, 185, 318}, 337)
    require(subset(337, H, 2) <= S and T-S <= subset(337, H, 3), 'order seven')
    print('Examples: 151, 1091, 337 checked')


def main():
    total = 0
    for r in range(3, 9):
        for i in range(6):
            for j in range(6):
                w = W(r, i, j)
                require(sorted_vectors(r, i, j) == w, (r, i, j))
                require((w > 0) == (r >= 4 and min(i, j) > 0 and
                                    (i+1)*(j+1) >= r), (r, i, j))
                if r == 5:
                    require(w == 5*i*j*(i+j-2), (i, j))
                total += 1
    print('Universal triples (r, i, j) checked:', total)
    order_five()
    exact_norms()
    examples()
    total = 0
    for r, p in [(3, 13), (5, 151), (5, 1091), (7, 337), (7, 379),
                 (11, 3389), (11, 8009), (13, 14717)]:
        for i in range(5):
            for j in range(5):
                field(r, p, i, j)
                total += 1
    print('Full set comparisons on the grid:', total)
    print('Section 7: r i j p gain W')
    for r, i, j, p, gain, bound in [
            (5, 2, 6, 1091, 5, 360), (5, 2, 6, 10000121, 360, 360),
            (7, 1, 3, 337, 7, 56), (7, 1, 3, 9999991, 56, 56),
            (11, 2, 3, 9999991, 495, 495), (13, 3, 3, 9999991, 1430, 1430)]:
        S, T = layers(p, subgroup(p, r), i, j)
        require((len(T-S), W(r, i, j)) == (gain, bound), (r, i, j, p))
        print(r, i, j, p, len(T-S), W(r, i, j))
    for r, i, j, p, w in [(5, 1, 2, 10000121, 10), (7, 2, 2, 9999991, 70)]:
        S, T = layers(p, subgroup(p, r), i, j)
        require(len(T-S) == W(r, i, j) == w, (r, i, j, p))
    print('Additional large-field comparisons: 2')
    S, T = layers(5, (1,)*5, 1, 2)
    require(S == {0, 1, 3, 4} and T-S == {2} and W(5, 1, 2) == 10, 'repeated list')
    require((2+16) % 31 == (4-1-16) % 31 == (-13) % 31, 'signed example')
    print('Repeated-list and modulo 31 examples checked')
    union_checks()
    print('PASS')


def union_checks():
    # All lists of length 2 to 6 over Z/4Z with zero sum, up to permutation.
    seen = 0
    for r in range(2, 7):
        for H in combinations_with_replacement(range(4), r):
            if sum(H) % 4:
                continue
            for k in range(7):
                u = v = 0
                for i in range(k+1):
                    S = ordinary(4, H, i, k-i)
                    u |= sum(1 << a for a in S)
                    v |= shifted(4, H, i, k-i)
                require(u == v, (H, k, u, v))
                seen += 1
    print('Unions across signs in Z/4Z:', seen)
    n = 0
    for p in (5, 7, 13, 17, 19, 29, 31):
        for r in range(2, p, 2):
            if (p-1) % r or r > 12:
                continue
            H = tuple(a for a in range(1, p) if pow(a, r, p) == 1)
            require(len(H) == r, (p, r))
            for i in range(4):
                for j in range(4):
                    S = ordinary(p, H, i, j)
                    require(sum(1 << v for v in S) == shifted(p, H, i, j), (p, r, i, j))
                    n += 1
    print('Even subgroup orders:', n)


if __name__ == '__main__':
    main()
