#!/usr/bin/env python3
"""Bounded independent checks, with no imports from the research implementation.

Three paths: successive modular multiplication, group-kernel/valuation counts,
and Seraj's closed formula using exact rational arithmetic. The ordinary proof
in the notes, rather than this finite grid, establishes uniqueness.
"""
from fractions import Fraction
from math import gcd
import json


def valuation(k, p):
    s = 0
    while k % p == 0:
        k //= p
        s += 1
    return s


def unit_count(p, k, e):
    if e < 1:
        raise ValueError('No unit formula at exponent zero')
    if p != 2:
        return (p-1) * p**(e-1) // (gcd(k, p-1) * p**min(valuation(k, p), e-1))
    if e == 1:
        return 1
    return 2**(e-1) // (gcd(k, 2) * gcd(k, 2**max(e-2, 0)))


def partition_count(p, k, e):
    if e == 0:
        return 1
    # Each nonzero image has valuation k*v and a unit part modulo p^(e-k*v).
    return 1 + sum(unit_count(p, k, e-k*v) for v in range((e-1)//k+1))


def closed_count(p, k, e):
    if k < 2 or e < 1:
        raise ValueError('Closed-form comparison uses the published k>=2,e>=1 domain')
    beta = valuation(k, p) if p != 2 else (0 if k % 2 else valuation(k, 2)+1)
    gamma = e % k or k
    alpha = (p-1)//gcd(k, p-1)
    power = lambda j: Fraction(p**j, 1) if j >= 0 else Fraction(1, p**(-j))
    first = power(k-beta-1) * Fraction(p**e-p**gamma, p**k-1)
    last = power(gamma-beta-1)
    ceiling = -((-last.numerator)//last.denominator)
    result = 1 + alpha*(first+ceiling)
    if result.denominator != 1:
        raise ValueError('Nonintegral closed-form output')
    return result.numerator


def main():
    cap, maximum_k = 4096, 16
    primes = (2, 3, 5, 7, 11, 13)
    comparisons = closed_comparisons = recurrence_cases = 0
    exceptions = []
    for p in primes:
        counts = {k: {0: 1} for k in range(1, maximum_k+1)}
        e = 1
        while p**e <= cap:
            modulus = p**e
            current = [1]*modulus
            for k in range(1, maximum_k+1):
                current = [(r*x) % modulus for x, r in enumerate(current)]
                direct = len(set(current))
                if direct != partition_count(p, k, e):
                    raise ValueError(('partition mismatch', p, k, e))
                comparisons += 1
                if k >= 2:
                    if direct != closed_count(p, k, e):
                        raise ValueError(('closed formula mismatch', p, k, e))
                    closed_comparisons += 1
                counts[k][e] = direct
                if e >= k+1:
                    d = direct-p*counts[k][e-1]-counts[k][e-k]+p*counts[k][e-k-1]
                    expected = -1 if (p, k, e) == (2, 2, 3) else 0
                    if d != expected:
                        raise ValueError(('recurrence mismatch', p, k, e))
                    recurrence_cases += 1
                    if d:
                        exceptions.append([p, k, e, d])
            e += 1
    if exceptions != [[2, 2, 3, -1]]:
        raise ValueError('Expected exception missing')
    return {'status': 'PASS', 'primes': primes, 'maximum_k': maximum_k,
            'maximum_modulus': cap, 'image_comparisons': comparisons,
            'closed_formula_comparisons': closed_comparisons,
            'recurrence_comparisons': recurrence_cases, 'exceptions': exceptions,
            'arithmetic': 'integers and Fraction; no floating-point equality',
            'scope': 'finite implementation checks; uniqueness requires ordinary proof'}


if __name__ == '__main__':
    print(json.dumps(main(), indent=2))
