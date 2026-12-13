#!/usr/bin/env python3
"""Request-bound certificate replay; deliberately imports no powersum modules.

This checker is a separate reference implementation, not a formally verified kernel.
"""
import argparse
import json
import math
import re
from pathlib import Path


def reject(condition, message):
    if not condition:
        raise ValueError(message)


def decimal(text):
    reject(type(text) is str and bool(re.fullmatch(r"0|-?[1-9][0-9]*", text)), "Invalid decimal integer")
    return int(text)


def load_json(path):
    """Reject duplicate keys, non-JSON numbers and oversized evidence before replay."""
    reject(path.stat().st_size <= 5_000_000, "Certificate/request file size limit")
    def pairs(items):
        out = {}
        for key, value in items:
            reject(key not in out, "Duplicate JSON key")
            out[key] = value
        return out
    def constant(_):
        raise ValueError("Non-finite JSON number")
    return json.loads(path.read_text(), object_pairs_hook=pairs, parse_constant=constant)


def power(a, n, modulus):
    value = 1
    for _ in range(n):
        value = value * a % modulus
    return value % modulus


def validate_request(request, structure=False):
    keys = {"equation", "domain", "primitive"} if structure else {"equation", "domain", "modulus", "primitive", "bounds"}
    reject(type(request) is dict and set(request) == keys, "Unexpected request fields")
    e = request["equation"]
    reject(type(e) is dict and set(e) == {"n", "p", "q", "c"}, "Equation fields")
    reject(all(type(e[k]) is int and e[k] >= 0 for k in ("n", "p", "q")), "Parameter types")
    c = decimal(e["c"])
    reject(request["domain"] in ("positive", "nonnegative", "integer"), "Domain")
    reject(type(request["primitive"]) is bool, "Primitive flag")
    reject(not request["primitive"] or e["p"]+e["q"] > 0, "Empty primitive tuple")
    reject(e["n"] <= 64 and e["p"]+e["q"] <= 8, "Reference resource limits")
    return e["n"], e["p"], e["q"], c


def check(certificate, expected_request):
    """The caller supplies the intended request; context is never inferred from evidence."""
    reject(type(certificate) is dict and set(certificate) == {"schema_version", "kind", "request", "evidence", "condition", "generation"}, "Certificate fields")
    reject(certificate["schema_version"] == "1", "Unknown schema version")
    # JSON bools and ints compare equal in Python; serialization binds their types too.
    reject(json.dumps(certificate["request"], sort_keys=True) == json.dumps(expected_request, sort_keys=True), "Certificate belongs to another request")
    reject(type(certificate["generation"]) is dict and set(certificate["generation"]) == {"method", "implementation"}
           and all(type(v) is str and v for v in certificate["generation"].values()), "Missing generation provenance")
    if certificate["kind"] == "sixth-unit-structure":
        return check_structure(certificate, expected_request)
    reject(certificate["kind"] == "residue-reachability", "Unknown certificate kind")
    n, p, q, c = validate_request(expected_request)
    m = expected_request["modulus"]
    reject(type(m) is int and 2 <= m <= 512, "Invalid modulus")
    reject(n != 0 or expected_request["domain"] == "positive" or p+q == 0, "Undefined degree-zero domain")
    ev = certificate["evidence"]
    reject(type(ev) is dict and set(ev) == {"coordinate_residues", "signed_power_gcd_images", "layers"}, "Evidence fields")
    bounds = expected_request["bounds"]
    reject(bounds is None or type(bounds) is list and len(bounds) == p+q, "Interval count")
    domains = []
    for i in range(p+q):
        if bounds is None:
            domains.append(list(range(m)))
            continue
        bound = bounds[i]
        reject(type(bound) is dict and set(bound) == {"lower", "upper"}, "Interval fields")
        lo, hi = decimal(bound["lower"]), decimal(bound["upper"])
        reject(expected_request["domain"] != "positive" or min(lo, hi) >= 1, "Positive interval")
        reject(expected_request["domain"] != "nonnegative" or min(lo, hi) >= 0, "Nonnegative interval")
        domains.append([r for r in range(m) if lo + ((r-lo) % m) <= hi])
    reject(json.dumps(ev["coordinate_residues"]) == json.dumps(domains), "Incomplete or incorrect coordinate residues")
    stride = m+1
    state = bytearray(m*stride); state[m] = 1
    layers = [[[0, m]]]
    images = []
    work = 0
    for i, domain in enumerate(domains):
        sign = 1 if i < p else -1
        # Independent arithmetic and dense state replay, not the generator's set update.
        options = sorted(set(((sign*power(r, n, m)) % m, math.gcd(r, m)) for r in domain))
        images.append([list(v) for v in options])
        active = [(pos//stride, pos % stride) for pos, present in enumerate(state) if present]
        work += len(active)*len(options)
        reject(work <= 3_000_000, "Replay transition budget exceeded")
        new = bytearray(m*stride)
        for term, divisor in options:
            for partial, g in active:
                new[((partial+term) % m)*stride+math.gcd(g, divisor)] = 1
        state = new
        layers.append([[pos//stride, pos % stride] for pos, yes in enumerate(state) if yes])
    reject(json.dumps(ev["signed_power_gcd_images"]) == json.dumps(images), "Power image mismatch")
    reject(json.dumps(ev["layers"]) == json.dumps(layers), "Missing, extra or corrupted transition state")
    admissible = [r for r in range(m) if any(state[r*stride+g] for g in range(m+1) if not expected_request["primitive"] or g == 1)]
    condition = {"admissible_targets": admissible, "target_feasible": c % m in admissible}
    reject(type(certificate["condition"]) is dict and json.dumps(certificate["condition"], sort_keys=True) == json.dumps(condition, sort_keys=True), "False conclusion")
    return {"valid": True, "guarantee": "necessary_condition" if condition["target_feasible"] else "local_obstruction",
            "global_existence_established": False, "finite_search_coverage_established": False}


def check_structure(cert, request):
    n, p, q, c = validate_request(request, structure=True)
    reject((n, p, q, c, request["domain"], request["primitive"]) == (6, 5, 1, 0, "positive", True), "Structure theorem assumptions differ")
    reject(type(cert["evidence"]) is list and len(cert["evidence"]) == 3, "Structure evidence length")
    for item, (ell, m) in zip(cert["evidence"], ((2, 8), (3, 9), (7, 7))):
        values = [power(r, 6, m) for r in range(m)]
        reject(all(value == int(r % ell != 0) for r, value in enumerate(values)), "Unit-image bridge fails")
        masks = []
        for mask in range(64):
            bits = [(mask >> (5-i)) & 1 for i in range(6)]
            if mask and (sum(bits[:5])-bits[5]) % m == 0:
                reject(bits[5] == 1 and sum(bits[:5]) == 1, "Unit-count conclusion fails")
                masks.append(bits)
        expected = {"prime": ell, "modulus": m, "residue_values": values, "admissible_unit_masks": masks}
        reject(type(item) is dict and json.dumps(item, sort_keys=True) == json.dumps(expected, sort_keys=True), "Structure evidence mismatch")
    expected = {"target_coprime_to": 42, "lhs_units_per_prime": [1, 1, 1], "minimum_multiples_of_42": 2,
                "lifted_moduli": ["64", "729", "117649"]}
    reject(json.dumps(cert["condition"], sort_keys=True) == json.dumps(expected, sort_keys=True), "Structure conclusion mismatch")
    # Union of three singleton exception sets has size <=3, so >=2 of five positions remain.
    reject(5-3 >= expected["minimum_multiples_of_42"], "Intersection bound")
    return {"valid": True, "guarantee": "necessary_condition", "global_existence_established": False,
            "finite_search_coverage_established": False,
            "trusted_mathematical_bridge": "integer reduction, gcd necessity, divisibility of powers and union bound; see T112"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("request", type=Path)
    parser.add_argument("certificate", type=Path)
    args = parser.parse_args()
    print(json.dumps(check(load_json(args.certificate), load_json(args.request))))
