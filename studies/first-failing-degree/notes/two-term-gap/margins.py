"""Fixed-margin filters for two-term orbit gaps. Python 3.12."""
from collections import Counter
from math import isqrt


def squares(total, cells):
    q, r = divmod(total, cells)
    return q * total + (q + 1) * r


def minimum(f, hi):
    lo = 0
    while lo < hi:
        mid = (lo + hi) // 2
        if f(mid) <= f(mid + 1):
            hi = mid
        else:
            lo = mid + 1
    return f(lo)


def bounds(b, d):
    # Called for b >= 6, d >= 3 odd.
    total = b*d - 1
    moment = total + (d-1)*(d-2)
    if total**2 > (b*b-12)*moment:
        return 0
    if squares(total, b*b-12) > moment:
        return 1
    row = squares(d-1, b-4) + 8*squares(d, b-1) + (b-9)*squares(d, b)
    if row > moment:
        return 2
    def cost(x, energy):
        rest = total-3*(d-1-x)
        cells = b*b-3*b+3
        copies = 3
        if energy:
            copies += 1
            rest -= d-x
            cells -= b-1
        bulk = squares(d-1-2*x, b-6) if b>6 else 0
        return copies*(x*x+bulk) + energy*d + squares(rest, cells)
    for energy in (0,1):
        hi = (d-1)//2
        result = cost(hi,energy) if b==6 else minimum(lambda x: cost(x,energy),hi)
        if result > moment:
            return 3+energy
    return 5


def run(limit):
    end = limit**4//12 + 1
    prime = bytearray([1])*(end+1)
    for i in range(2, isqrt(end)+1):
        if prime[i]:
            prime[i*i::i] = bytes((end-i*i)//i + 1)
    counts = Counter()
    maxima = [0]*6
    for b in range(4, limit+1, 2):
        for d in range(3, b**3//12+1, 2):
            p = b*d+1
            if not prime[p]:
                continue
            if b < 6:
                assert (p-2)**2 > (b*b-12)*(p-2+(d-1)*(d-2))
                continue
            level = bounds(b, d)
            counts[level] += 1
            for i in range(level+1):
                maxima[i] = max(maxima[i], p)
    print(limit, counts, maxima)


if __name__ == '__main__':
    run(84)
    run(100)
