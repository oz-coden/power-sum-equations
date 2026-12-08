"""Set-based finite residue generation and explicit request-bound certificates."""
from itertools import product
from math import gcd
import re
from .model import Equation

MAX_MODULUS = 512
MAX_COORDINATES = 8


def residue_domains(eq, modulus, bounds=None):
    if type(modulus) is not int or not 2 <= modulus <= MAX_MODULUS or eq.n > 64 or eq.k > MAX_COORDINATES:
        raise ValueError("Certificate reference resource limits exceeded")
    if eq.n == 0 and eq.domain != "positive" and eq.k:
        raise ValueError("Degree zero certificate requires the positive domain")
    if bounds is None:
        return [list(range(modulus)) for _ in range(eq.k)]
    if type(bounds) is not list or len(bounds) != eq.k:
        raise ValueError("One closed interval per coordinate required")
    result = []
    for interval in bounds:
        if type(interval) is not dict or set(interval) != {"lower", "upper"}:
            raise ValueError("Invalid interval keys")
        if any(type(interval[k]) is not str or not re.fullmatch(r"0|-?[1-9][0-9]*", interval[k]) for k in ("lower", "upper")):
            raise ValueError("Bounds must be canonical decimal strings")
        lo, hi = int(interval["lower"]), int(interval["upper"])
        if str(lo) != interval["lower"] or str(hi) != interval["upper"]:
            raise ValueError("Bounds must be canonical decimal strings")
        if eq.domain == "positive" and min(lo, hi) < 1 or eq.domain == "nonnegative" and min(lo, hi) < 0:
            raise ValueError("Interval outside domain")
        result.append(list(range(modulus)) if hi-lo+1 >= modulus else sorted({a % modulus for a in range(lo, hi+1)}))
    return result


def request_for(eq, modulus, *, primitive=False, bounds=None):
    if type(primitive) is not bool or primitive and not eq.k:
        raise ValueError("Primitive restriction is undefined for empty tuples")
    residue_domains(eq, modulus, bounds)
    return {"equation": {"n": eq.n, "p": eq.p, "q": eq.q, "c": str(eq.c)},
            "domain": eq.domain, "modulus": modulus, "primitive": primitive, "bounds": bounds}


def validate_request(request):
    """Canonical v1 request contract shared by generation and auxiliary enumeration."""
    if type(request) is not dict or set(request) != {"equation", "domain", "modulus", "primitive", "bounds"}:
        raise ValueError("Unexpected request fields")
    pars = request["equation"]
    if type(pars) is not dict or set(pars) != {"n", "p", "q", "c"}:
        raise ValueError("Invalid equation fields")
    if type(pars["c"]) is not str or not re.fullmatch(r"0|-?[1-9][0-9]*", pars["c"]):
        raise ValueError("Canonical decimal constant required")
    if type(request["domain"]) is not str:
        raise ValueError("Invalid domain type")
    eq = Equation(pars["n"], pars["p"], pars["q"], int(pars["c"]), request["domain"])
    canonical = request_for(eq, request["modulus"], primitive=request["primitive"], bounds=request["bounds"])
    if request != canonical:
        raise ValueError("Noncanonical request")
    return eq


def generate(request):
    eq = validate_request(request)
    m = request["modulus"]
    residues = residue_domains(eq, m, request["bounds"])
    states, layers, images = {(0, m)}, [[[0, m]]], []
    work = 0
    for i, allowed in enumerate(residues):
        sign = 1 if i < eq.p else -1
        image = sorted({(sign * pow(r if eq.n else 1, eq.n, m) % m, gcd(r, m)) for r in allowed})
        work += len(states) * len(image)
        if work > 3_000_000:
            raise ValueError("Certificate transition budget exceeded")
        images.append([list(v) for v in image])
        states = {((total + term) % m, gcd(g, rg)) for total, g in states for term, rg in image}
        layers.append([list(v) for v in sorted(states)])
    admissible = sorted({total for total, g in states if not request["primitive"] or g == 1})
    return {"schema_version": "1", "kind": "residue-reachability", "request": request,
            "evidence": {"coordinate_residues": residues, "signed_power_gcd_images": images, "layers": layers},
            "condition": {"admissible_targets": admissible, "target_feasible": eq.c % m in admissible},
            "generation": {"method": "set convolution with gcd state", "implementation": "powersum/modular.py"}}


def enumerate_residue_tuples(request, cap=100_000):
    """Explicit finite good/bad residue tuples, only when below the stated cap."""
    eq = validate_request(request)
    if type(cap) is not int or cap < 0:
        raise ValueError("Enumeration cap must be a nonnegative integer")
    domains = residue_domains(eq, request["modulus"], request["bounds"])
    total = 1
    for domain in domains:
        total *= len(domain)
    if total > cap:
        raise ValueError("Explicit residue tuple cap exceeded")
    good, bad = [], []
    m = request["modulus"]
    for values in product(*domains):
        g = m
        for a in values:
            g = gcd(g, a)
        value = sum((1 if i < eq.p else -1) * (pow(a, eq.n, m) if eq.n else 1) for i, a in enumerate(values))
        (good if value % m == eq.c % m and (not request["primitive"] or g == 1) else bad).append(list(values))
    return {"accepted": good, "excluded": bad}


def sixth_structure_certificate():
    evidence = []
    for ell, m in ((2, 8), (3, 9), (7, 7)):
        masks = [list(bits) for bits in product((0, 1), repeat=6)
                 if any(bits) and (sum(bits[:5])-bits[5]) % m == 0]
        evidence.append({"prime": ell, "modulus": m,
                         "residue_values": [pow(r, 6, m) for r in range(m)], "admissible_unit_masks": masks})
    return {"schema_version": "1", "kind": "sixth-unit-structure",
            "request": {"equation": {"n": 6, "p": 5, "q": 1, "c": "0"}, "domain": "positive", "primitive": True},
            "evidence": evidence,
            "condition": {"target_coprime_to": 42, "lhs_units_per_prime": [1, 1, 1],
                          "minimum_multiples_of_42": 2, "lifted_moduli": ["64", "729", "117649"]},
            "generation": {"method": "unit-mask enumeration", "implementation": "powersum/modular.py"}}


def passes_congruences(eq, x, y, moduli, primitive=False):
    """Tuple filter; no probabilistic product of individual survival rates."""
    eq.validate_bases(x, y)
    moduli = tuple(moduli)
    if type(primitive) is not bool or any(type(m) is not int or m < 2 for m in moduli):
        raise ValueError("Boolean primitive flag and integer moduli >=2 required")
    values = (*x, *y)
    for m in moduli:
        if (sum(pow(a, eq.n, m) for a in x)-sum(pow(a, eq.n, m) for a in y)-eq.c) % m:
            return False
        if primitive:
            g = m
            for a in values:
                g = gcd(g, a)
            if g != 1:
                return False
    return True
