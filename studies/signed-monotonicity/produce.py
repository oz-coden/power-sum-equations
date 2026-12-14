"""Enumerate reachable multiplicative orbits on odd prime powers."""

import json
import resource
import signal
from math import gcd, isqrt
from pathlib import Path


def subgroups(bound):
    for ell in range(3, bound + 1, 2):
        if any(ell % i == 0 for i in range(3, isqrt(ell) + 1, 2)):
            continue
        n = ell
        while n <= bound:
            for d in range(5, ell, 2):
                if (ell - 1) % d == 0:
                    yield n, (n - n // ell) // d, d
            n *= ell


def profiles(n, m, d, target=None):
    # A generator of the power subgroup suffices. Each nonzero orbit
    # has d members, even on multiples of the underlying prime.
    for x in range(1, n):
        if gcd(x, n) != 1:
            continue
        h = pow(x, m, n)
        group = {pow(h, i, n) for i in range(d)}
        if len(group) == d:
            break
    else:
        raise ValueError("missing generator")
    label = [0] * n
    orbits = {0: [0]}
    for r in range(1, n):
        if not label[r]:
            orbit = [r * u % n for u in group]
            orbits[r] = orbit
            for y in orbit:
                label[y] = r
    if d * (len(orbits) - 1) != n - 1:
        raise ValueError("orbit size")
    # S + H = H(S + 1) for invariant S. Fill the other half by negation.
    step = {r: {r} | {label[(y + 1) % n] for y in orbit}
            for r, orbit in orbits.items()}
    neg = {r: label[-r] for r in orbits}
    layer = [{0}]
    rows = []
    holes = []
    for k in range(n):
        row = [1 + d * (len(s) - 1) for s in layer]
        rows.append(row)
        if k == target:
            holes = [sorted(orbits.keys() - s) for s in layer[:k // 2 + 1]]
        if min(row) == n:
            if target is not None and target > k:
                raise ValueError("target after stopping row")
            return rows, holes
        new = [set() for _ in range(k + 2)]
        for p in range(k + 1, k // 2, -1):
            reached = set().union(*(step[r] for r in layer[p - 1]))
            new[p] = reached
            if p != k + 1 - p:
                new[k + 1 - p] = {neg[r] for r in reached}
        layer = new
    raise ValueError("failed to saturate")


def controls(n, m, cap):
    image = {pow(x, m, n) for x in range(n)}
    layer = [{0}]
    rows = [[1]]
    for _ in range(cap):
        negative = {(x - y) % n for x in layer[0] for y in image}
        layer = [negative] + [{(x + y) % n for x in s for y in image} for s in layer]
        rows.append(list(map(len, layer)))
    return rows


def run(plan):
    survey = {}
    examples = {}
    for n, m, d in subgroups(plan["bound"]):
        survey[f"{n}/{m}"] = profiles(n, m, d)[0]
    for n, m, k in plan["missing"]:
        rows, holes = profiles(n, m, (n - 1) // gcd(m, n - 1), k)
        examples[f"{n}/{m}"] = {"rows": rows, "holes": holes}
    a, b, m, cap = plan["product"]
    left = examples[f"{a}/{m}"]["rows"]
    right = examples[f"{b}/{m}"]["rows"]
    product = [[x * y for x, y in zip(left[k], right[k], strict=True)]
               for k in range(cap + 1)]
    return {"scope": plan, "survey": survey, "examples": examples, "product": product,
            "extra": [controls(*case) for case in plan["extra"]]}


if __name__ == "__main__":
    signal.alarm(240)
    resource.setrlimit(resource.RLIMIT_AS, (512 << 20, 512 << 20))
    config = json.loads(Path(__file__).with_name("plan.json").read_bytes())
    result = run(config)
    Path("generated").mkdir(exist_ok=True)
    with Path("generated/profiles.json").open("x") as out:
        json.dump(result, out, sort_keys=True)
