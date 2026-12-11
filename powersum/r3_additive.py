"""Small cyclic-bitset reference for the fixed R3-002 residue experiment."""
from collections import Counter

def require_int(x, lo, hi):
    if type(x) is not int or not lo <= x <= hi:
        raise ValueError('R3-002 integer contract')

def members(bits, M):
    return [x for x in range(M) if bits >> x & 1]

def add(A, B, M):
    full = (1 << M) - 1
    if A == full or B == full:
        return full
    if A.bit_count() < B.bit_count():
        A, B = B, A
    result = 0
    while B:
        unit = B & -B
        shift = unit.bit_length() - 1
        result |= ((A << shift) | (A >> (M-shift))) & full
        B -= unit
        if result == full:
            break
    return result

def negate(A, M):
    return sum(1 << ((-x) % M) for x in members(A, M))

def compute(m, M, K, thresholds=True):
    require_int(m, 0, 64); require_int(M, 2, 256); require_int(K, 0, 10)
    fibers = Counter(pow(x, m, M) for x in range(M))
    R = sum(1 << x for x in fibers); full = (1 << M)-1
    pure = [1]
    while len(pure) <= K or (thresholds and m > 0 and pure[-1] != full):
        pure.append(add(pure[-1], R, M))
        if thresholds and m and len(pure) > M and pure[-1] != full:
            raise ValueError('positive saturation upper bound')
    T = next((i for i, v in enumerate(pure) if v == full), None)
    frontier = None
    if thresholds and m:
        frontier = []
        q = T
        for p in range(T+1):
            while q > 0 and add(pure[p], negate(pure[q-1], M), M) == full:
                q -= 1
            frontier.append([p, q])
    table = {(p,k-p): add(pure[p], negate(pure[k-p],M), M)
             for k in range(K+1) for p in range(k+1)}
    return {'R': R, 'fibers': [[r,str(fibers[r])] for r in sorted(fibers)],
            'pure': pure, 'table': table, 'frontier': frontier,
            'tau_plus': T if thresholds and m else None,
            'tau_exists': min(p+q for p,q in frontier) if frontier else None,
            'tau_all': max(p+q for p,q in frontier) if frontier else None}
