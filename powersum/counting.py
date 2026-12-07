"""Closed counts for the audited positive-domain boundary cases."""
from math import comb, gcd, lcm


def linear_box_count(p, q, c, height):
    """Ordered positive solutions to sum(x)-sum(y)=c in [1,H]^(p+q)."""
    if any(type(v) is not int for v in (p, q, c, height)) or min(p, q, height) < 0:
        raise ValueError("Invalid integer counts or height")
    k = p+q
    if k == 0:
        return int(c == 0)
    if height == 0:
        return 0
    target = c-p+q*height
    return sum((-1)**j * comb(k, j) * comb(target-j*height+k-1, k-1)
               for j in range(k+1) if target-j*height >= 0)


def degree_zero_count(p, q, c, height):
    if any(type(v) is not int for v in (p, q, c, height)) or min(p, q, height) < 0:
        raise ValueError("Invalid integer counts or height")
    return height ** (p+q) if c == p-q else 0


def crt_pair(a, m, b, n):
    """Generalized CRT; return (least residue, lcm), or None for incompatibility."""
    if any(type(v) is not int for v in (a, m, b, n)) or min(m, n) < 1:
        raise ValueError("Positive exact moduli required")
    g = gcd(m, n)
    if (b-a) % g:
        return None
    v = ((b-a)//g * pow(m//g, -1, n//g)) % (n//g)
    modulus = lcm(m, n)
    return (a+m*v) % modulus, modulus
