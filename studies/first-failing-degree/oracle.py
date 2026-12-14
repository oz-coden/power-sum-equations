"""Prime-first sieve, sampled coverage certificates and exhaustive orbit closures."""

import json
import resource
import signal
import sys
from hashlib import sha256
from itertools import combinations
from math import gcd, prod
from pathlib import Path


def primes(limit):
    marked = bytearray(limit + 1)
    for p in range(2, limit + 1):
        if marked[p]:
            continue
        if p*p <= limit:
            marked[p*p::p] = bytes([1]) * ((limit - p*p) // p + 1)
        if p != 2:
            yield p


def domain(degrees):
    # d >= b^3 always satisfies the strict inequality for even b>=2.
    targets = {str(m): [] for m in degrees}
    catalogue = {}
    for p in primes(max(degrees)**4 + 1):
        for m in degrees:
            b = gcd(p - 1, m)
            d = (p - 1) // b
            if d <= 1 or d % 2 == 0:
                continue
            v, q = m, p
            while True:
                # Cauchy-Schwarz before polynomial expansion.
                if q != p or (p-2)**2 <= (b*b-1) * (p-2+(d-1)*(d-2)):
                    targets[str(m)].append([b, q])
                    catalogue[b, q] = (m, p, d)
                if v % p:
                    break
                v //= p
                q *= p
    for pairs in targets.values():
        pairs.sort()
    return targets, catalogue


def certificate(p, m, d):
    # Positive witnesses only. Failing to fill the sets triggers full enumeration.
    b = (p - 1) // d
    plus, minus = {1}, {1, p - 1}
    for x in range(2, min(4097, p)):
        y = pow(x, m, p)
        plus.add(pow(y + 1, d, p))
        if y != 1:
            minus.add(pow(y - 1, d, p))
        if len(plus) == len(minus) == b:
            return True
    return False


def profiles(q, m, d):
    h = {pow(x, m, q) for x in range(q)} - {0}
    if len(h) != d:
        raise ValueError("unexpected unit image")
    ids = [0] * q
    orbits = [[0]]
    for i in range(1, q):
        if ids[i]:
            continue
        orbit = [(i * t) % q for t in h]
        for j in orbit:
            ids[j] = len(orbits)
        orbits.append(orbit)
    if d * (len(orbits) - 1) != q - 1:
        raise ValueError("non-free orbit")
    forward = [{i} | {ids[(x + 1) % q] for x in orbit}
               for i, orbit in enumerate(orbits)]
    backward = [{i} | {ids[x - 1] for x in orbit} for i, orbit in enumerate(orbits)]
    layer = [{0}]
    out = []
    for _ in range(q):
        sizes = [sum(len(orbits[i]) for i in s) for s in layer]
        out.append(sizes)
        if min(sizes) == q:
            return out
        layer = [set().union(*(backward[i] for i in s)) for s in layer] + [
            set().union(*(forward[i] for i in layer[-1]))]
    raise ValueError("incomplete enumeration")


def products(group, cap=None):
    # Enumerate subsets of prime powers and reject non-coprime choices.
    for size in range(2, len(group) + 1):
        for chosen in combinations(sorted(group), size):
            moduli = [q for q, _ in chosen]
            n = prod(moduli)
            if cap and n >= cap:
                continue
            if any(gcd(q, n // q) != 1 for q in moduli):
                continue
            yield chosen, n, list(map(prod, zip(*(group[key] for key in chosen), strict=True)))


def combine(targets, detailed):
    out = {}
    for m, pairs in targets.items():
        available = {(q, b): detailed.get(f"{b}/{q}", []) for b, q in pairs}
        for k in range(4, max(map(len, available.values()))):
            group = {key: r[k] for key, r in available.items()
                     if len(r) > k and len(set(r[k])) > 1}
            for _, n, row in products(group):
                out[f"{m}/{k}/{n}"] = row
    return out


def small(limit):
    varying, pairs, groups = {}, {}, {}
    for q in range(3, limit + 1, 2):
        p = next(i for i in range(3, q + 1) if q % i == 0)
        rest = q
        while rest % p == 0:
            rest //= p
        if rest != 1:
            continue
        for b in range(2, p, 2):
            d, r = divmod(p - 1, b)
            if r or d <= 1 or d % 2 == 0:
                continue
            for k, v in enumerate(profiles(q, b*(q//p), d)):
                if k >= 4 and len(set(v)) > 1:
                    varying[f"{k}/{q}/{d}"] = v
                    groups.setdefault(k, {})[q, d] = v
    for k, group in groups.items():
        for ((a, d), (b, e)), _, row in products(group, 2281):
            pairs[f"{k}/{a}/{d}/{b}/{e}"] = row
    return {"varying": varying, "pairs": pairs}


def witness(n, m, k):
    image = {pow(x, m, n) for x in range(n)}
    sums = [{0}]
    for _ in range(k):
        sums.append({(x + y) % n for x in sums[-1] for y in image})
    return [len({(x - y) % n for x in sums[i] for y in sums[k-i]}) for i in range(k+1)]


def control(a, b, m, k):
    # Work on the full product. The image in this control has only 16 elements.
    n = a*b
    image = {pow(x, m, n) for x in range(n)}
    mask = (1 << n) - 1
    layer = [1]
    for _ in range(k):
        new = []
        for j in range(len(layer) + 1):
            bits = layer[j-1] if j else layer[0]
            value = 0
            for t in image:
                value |= bits << (t if j else (-t) % n)
            new.append((value & mask) | (value >> n))
        layer = new
    return [x.bit_count() for x in layer]


def expected(plan):
    targets, catalogue = domain(plan["degrees"])
    full, detail = {}, {}
    for (b, q), (m, p, d) in catalogue.items():
        r = None if p == q and certificate(p, m, d) else profiles(q, m, d)
        if q == p and (r is None or len(r) == 3):
            full.setdefault(str(b), []).append(q)
        else:
            detail[f"{b}/{q}"] = r
    return {
        "scope": plan, "full": full, "profiles": detail, "by_degree": targets,
        "products": combine(targets, detail), "small": small(plan["small_factors"]),
        "witnesses": [witness(*args) for args in plan["witnesses"]],
        "control": control(*plan["control"]),
    }


def properties(row):
    k = len(row) - 1
    if row != row[::-1]:
        raise ValueError("broken reflection")
    return (
        all(x <= y for x, y in zip(row[:k//2], row[1:])),
        row[k//2] == max(row),
        row[0] == min(row),
        all(x + z <= 2*y for x, y, z in zip(row, row[1:], row[2:])),
    )


def check_claims(data):
    if data["scope"]["degrees"] != list(range(12, 37, 2)):
        raise ValueError("incomplete degree range")
    full = {(int(b), q) for b, qs in data["full"].items() for q in qs}
    detailed = {tuple(map(int, key.split("/"))): rows
                for key, rows in data["profiles"].items()}
    keys = {tuple(x) for pairs in data["by_degree"].values() for x in pairs}
    if full & detailed.keys() or keys != full | detailed.keys():
        raise ValueError("missing or repeated local condition")
    totals = [0, 0, 0, 0]
    failures = []
    for b, q in sorted(keys):
        rows = detailed.get((b, q))
        if rows is None:
            size = (q - 1) // b + 1
            rows = [[1], [size, size], [q, q, q]]
        if min(rows[-1]) != q or any(min(r) == q for r in rows[:-1]):
            raise ValueError("invalid saturation boundary")
        for k, row in enumerate(rows):
            if len(row) != k + 1 or not 1 <= min(row) <= max(row) <= q:
                raise ValueError("row shape or range")
            totals[0] += 1
            totals[1] += k + 1
            totals[2] += k // 2
            totals[3] += max(0, k - 1)
            flags = properties(row)
            if not all(flags):
                failures.append((b, q, k, flags))
    if failures != [(36, 7669, 2, (False,) * 4)]:
        raise ValueError("unexpected local failures")
    if len(full) != 21810 or len(keys) != 22247 or totals != [67297, 135980, 22981, 23633]:
        raise ValueError("survey cardinality")
    products = data["products"]
    if len(products) != 55 or sum(len(r)-2 for r in products.values()) != 177:
        raise ValueError("product count")
    small = data["small"]
    if min(int(x.split("/")[1]) for x in small["varying"]) != 31 or len(small["pairs"]) != 14:
        raise ValueError("small factors")
    if not all(all(properties(r)) for r in [*products.values(), *small["pairs"].values()]):
        raise ValueError("product failure")
    x, y, z = data["control"][:3]
    if x + z - 2*y != 75:
        raise ValueError("positive curvature control")
    if data["witnesses"] != [[7456, 7243, 7456], [14912, 14486, 14912],
                             [2053, 2262, 2243, 2262, 2053]]:
        raise ValueError("boundary witnesses")
    # Reconstruct the missing classes directly from pairs of powers.
    n = 7669
    image = {pow(x, 36, n) for x in range(n)}
    for sign, labels in [(1, {5027}), (-1, {1019, 6650})]:
        missing = set(range(n)) - {(x + sign*y) % n for x in image for y in image}
        if len(missing) != 213 * len(labels) or {pow(t, 213, n) for t in missing} != labels:
            raise ValueError("missing orbit labels")


if __name__ == "__main__":
    signal.alarm(240)
    resource.setrlimit(resource.RLIMIT_AS, (512 << 20, 512 << 20))
    config = json.loads(Path(__file__).with_name("plan.json").read_bytes())
    result = expected(config)
    check_claims(result)
    name = "degrees.json"
    if sys.argv[1:] == ["--expected"]:
        print(json.dumps({name: result}, separators=(",", ":")))
    else:
        raw = (Path("generated") / name).read_bytes()
        if json.dumps(json.loads(raw), sort_keys=True) != json.dumps(result, sort_keys=True):
            raise ValueError("degree survey mismatch")
        print(json.dumps({name: sha256(raw).hexdigest()}))
