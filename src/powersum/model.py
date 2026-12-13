"""Exact equation, transformation and classification contracts, version 1."""
from collections import Counter
from dataclasses import dataclass, replace
from functools import reduce
from itertools import product
from math import gcd

DOMAINS = {"positive", "nonnegative", "integer"}


@dataclass(frozen=True)
class Equation:
    n: int
    p: int
    q: int
    c: int = 0
    domain: str = "positive"

    def __post_init__(self):
        if any(type(v) is not int for v in (self.n, self.p, self.q, self.c)):
            raise ValueError("Equation parameters must be exact integers, not booleans")
        if min(self.n, self.p, self.q) < 0 or self.domain not in DOMAINS:
            raise ValueError("Invalid degree, counts or domain")

    @property
    def k(self):
        return self.p + self.q

    def labels(self):
        result = ["homogeneous" if self.c == 0 else "inhomogeneous"]
        if self.q == 0:
            result.append("positive-sum")
        if self.q == 1 and self.c == 0:
            result.append("single-target")
        if self.p == self.q and self.c == 0:
            result.append("balanced")
        result.append("degree-matched" if self.k == self.n else "over-degree" if self.k > self.n else "under-degree")
        if self.n <= 1 or self.k == 0:
            result.append("boundary")
        return result

    def validate_bases(self, x, y):
        if len(x) != self.p or len(y) != self.q:
            raise ValueError("Term counts differ from the fixed equation")
        for a in (*x, *y):
            if type(a) is not int:
                raise ValueError("Bases must be exact integers")
            if self.domain == "positive" and a <= 0 or self.domain == "nonnegative" and a < 0:
                raise ValueError("Base outside the specified domain")
            if self.n == 0 and a == 0:
                raise ValueError("0^0 is undefined by the research contract")

    def value(self, x, y):
        self.validate_bases(x, y)
        return sum(a ** self.n for a in x) - sum(a ** self.n for a in y)

    def is_solution(self, x, y):
        return self.value(x, y) == self.c


def side_orbit(x, y):
    """Only S_p x S_q, retaining the distinction between the two sides."""
    return tuple(sorted(x)), tuple(sorted(y))


def normal_form(eq, x, y):
    """Phase 0 storage normal form; no cancellation or gcd division."""
    eq.validate_bases(x, y)
    x, y = side_orbit(x, y)
    if eq.p == eq.q and eq.c == 0 and (y, x) < (x, y):
        x, y = y, x
    return x, y


def indecomposable(n, x, y):
    """No nonempty proper subset of combined labelled terms has signed sum zero."""
    states = {(0, 0)}
    for term in [a ** n for a in x] + [-a ** n for a in y]:
        states |= {(count + 1, value + term) for count, value in states}
    return all((count, 0) not in states for count in range(1, len(x) + len(y)))


def properties(eq, x, y):
    if not eq.is_solution(x, y):
        raise ValueError("Properties are defined here for solutions of the fixed equation")
    g = reduce(gcd, (*x, *y), 0)
    return {"gcd": g if eq.k else None, "primitive": g == 1 if eq.k else None,
            "nontrivial": not (eq.c == 0 and Counter(x) == Counter(y)),
            "cancellation_reduced": not bool(set(x) & set(y)),
            "indecomposable": indecomposable(eq.n, x, y),
            "height": max(map(abs, (*x, *y))) if eq.k else None}


def exchange(eq, x, y):
    if not eq.is_solution(x, y):
        raise ValueError("Not a solution")
    return replace(eq, p=eq.q, q=eq.p, c=-eq.c), tuple(y), tuple(x)


def scale(eq, x, y, t):
    if type(t) is not int or t <= 0 or not eq.is_solution(x, y):
        raise ValueError("Positive integer scale and an actual solution required")
    return replace(eq, c=(t ** eq.n) * eq.c), tuple(t * a for a in x), tuple(t * a for a in y)


def gcd_reduce(eq, x, y):
    if eq.n < 1 or not eq.k or not eq.is_solution(x, y):
        raise ValueError("gcd reduction requires a nonempty positive-degree solution")
    g = reduce(gcd, (*x, *y), 0)
    if g == 0:  # The all-zero point in a supplementary domain has no primitive representative.
        raise ValueError("All-zero tuple has no gcd-normalized representative")
    return replace(eq, c=eq.c // g ** eq.n), tuple(a // g for a in x), tuple(a // g for a in y)


def cancel_common(eq, x, y):
    if not eq.is_solution(x, y):
        raise ValueError("Not a solution")
    a, b = Counter(x), Counter(y)
    common = a & b
    return replace(eq, p=eq.p-sum(common.values()), q=eq.q-sum(common.values())), tuple(sorted((a-common).elements())), tuple(sorted((b-common).elements()))


def append_common(eq, x, y, values):
    if not eq.is_solution(x, y):
        raise ValueError("Not a solution")
    values = tuple(values)
    new_eq = replace(eq, p=eq.p+len(values), q=eq.q+len(values))
    new_x, new_y = tuple(x)+values, tuple(y)+values
    new_eq.validate_bases(new_x, new_y)
    return new_eq, new_x, new_y


def box_values(eq, height):
    if type(height) is not int or height < 0:
        raise ValueError("Height must be a nonnegative integer")
    if eq.n == 0 and eq.domain != "positive" and eq.k:
        raise ValueError("The requested box includes undefined 0^0; restrict the domain explicitly")
    if eq.domain == "positive":
        return range(1, height+1)
    if eq.domain == "nonnegative":
        return range(height+1)
    return range(-height, height+1)


def reference_solutions(eq, height, candidate_cap=1_000_000):
    """Complete ordered search of the specified small box; resource cap is explicit."""
    values = box_values(eq, height)
    if len(values) ** eq.k > candidate_cap:
        raise ValueError("Reference enumeration cap exceeded")
    return {(z[:eq.p], z[eq.p:]) for z in product(values, repeat=eq.k)
            if eq.is_solution(z[:eq.p], z[eq.p:])}


def count_solutions(eq, solutions):
    """Ordered predicates and two different orbit conventions, without silent filtering."""
    out = {"ordered": len(solutions), "side_orbits": len({side_orbit(x, y) for x, y in solutions}),
           "storage_orbits": len({normal_form(eq, x, y) for x, y in solutions})}
    attributes = [properties(eq, x, y) for x, y in solutions]
    for name in ("primitive", "nontrivial", "cancellation_reduced", "indecomposable"):
        out[name] = sum(item[name] is True for item in attributes)
    out["trivial"] = out["ordered"] - out["nontrivial"]
    out["primitive_nontrivial_reduced"] = sum(all(item[v] is True for v in ("primitive", "nontrivial", "cancellation_reduced")) for item in attributes)
    return out
