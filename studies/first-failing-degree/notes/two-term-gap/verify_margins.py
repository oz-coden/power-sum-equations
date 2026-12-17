"""Check identities on small fields and count the relaxed bound independently."""
from math import isqrt
from collections import Counter
from margins import bounds


def check(p, b):
    d = (p-1)//b
    H = {pow(i, b, p) for i in range(1, p)}
    # Build the table by coset labels, without inverse-pair pruning.
    labels = {pow(i, d, p) for i in range(1, p)}
    table = Counter((pow(i,d,p), pow(1-i,d,p)) for i in range(2,p))
    M = p-2+(d-1)*(d-2)
    assert sum(v*v for v in table.values()) == M
    x = table[1,1]
    assert x == table[1,p-1] == table[p-1,1]
    row = [table[1,i] for i in labels if i not in (1,p-1)]
    assert sum(row) == d-1-2*x
    A = H | {0}
    t = (p-len({(i-j)%p for i in A for j in A}))//d
    assert row.count(0) == t
    diag = sum(table[i,i]**2 for i in labels)
    assert diag == d + 2*x*x + sum(v*v for v in row)
    blocks = [(i,j) for i in labels for j in labels
              if 1 in (i,j) or i+j == p or i == j]
    assert sum(table[k] for k in blocks) == 4*d-3-4*x
    assert sum(table[k]**2 for k in blocks) == 4*(x*x+sum(v*v for v in row))+d
    if t >= 4:
        assert bounds(b,d) == 5
    return t >= 4


def main():
    checked = missing = 0
    for p in range(3, 601, 2):
        if any(p%i == 0 for i in range(2,isqrt(p)+1)):
            continue
        for b in range(6, p, 2):
            if (p-1)%b == 0 and ((p-1)//b)%2 and (p-1)//b >= 3:
                missing += check(p,b)
                checked += 1
    print("tables",checked,"at least four missing",missing)
    old = relaxed = exact = 0
    for b in range(6,85,2):
        for d in range(3,b**3//12+1,2):
            p = b*d+1
            if any(p%i == 0 for i in range(2,isqrt(p)+1)):
                continue
            M = p-2+(d-1)*(d-2)
            old += (p-2)**2 <= (b*b-12)*M
            ok = 16*d*d <= (b**3-8*b*b+28*b-32)*d + (b-2)*(b-6)
            relaxed += ok
            assert not ok or 16*d < b**3
            if bounds(b,d)==5:
                assert ok
                exact += 1
    print("old, relaxed, integer",old,relaxed,exact)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError("Enable assertions")
    main()
