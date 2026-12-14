"""Independent direct powers and cyclic bitsets, including the full CRT modulus."""

import json
import resource
import signal
import sys
from hashlib import sha256
from math import isqrt
from pathlib import Path


def cases(limit):
    # Sieve the least prime divisor. Enumerate the index, not the order.
    factor = list(range(limit + 1))
    for p in range(2, isqrt(limit) + 1):
        if factor[p] == p:
            for j in range(p * p, limit + 1, p):
                factor[j] = min(factor[j], p)
    for q in range(3, limit + 1, 2):
        p, rest = factor[q], q
        while rest % p == 0:
            rest //= p
        if rest != 1:
            continue
        for index in range(2, (p - 1) // 5 + 1, 2):
            size, remainder = divmod(p - 1, index)
            if not remainder and size % 2:
                yield q, index * (q // p)


def enumerate_rows(n, m, target=None, cap=None):
    image = {pow(x, m, n) for x in range(n)}
    minus = {(-x) % n for x in image}
    full = (1 << n) - 1

    def extend(bits, terms):
        if bits == full:
            return full
        joined = 0
        for a in terms:
            joined |= bits << a
        return (joined & full) | (joined >> n)

    rows, holes = [], []
    layer = [1]
    for k in range(n if cap is None else cap + 1):
        counts = [bits.bit_count() for bits in layer]
        if counts != counts[::-1]:
            raise ValueError("sign reversal")
        rows.append(counts)
        if k == target:
            for bits in layer[:k // 2 + 1]:
                unseen = {x for x in range(n) if not (bits >> x) & 1}
                representatives = []
                while unseen:
                    r = min(unseen)
                    orbit = {(r * h) % n for h in image if h}
                    if not orbit <= unseen:
                        raise ValueError("partial missing orbit")
                    unseen -= orbit
                    representatives.append(r)
                holes.append(representatives)
        if k == cap or (cap is None and all(bits == full for bits in layer)):
            return rows, holes
        # Explicitly compute both signs without reflecting a row.
        layer = [extend(bits, minus) for bits in layer] + [extend(layer[-1], image)]
    raise ValueError("incomplete coverage")


def expected(plan):
    survey, examples = {}, {}
    for n, m in cases(plan["bound"]):
        survey[f"{n}/{m}"] = enumerate_rows(n, m)[0]
    for n, m, k in plan["missing"]:
        rows, holes = enumerate_rows(n, m, target=k)
        examples[f"{n}/{m}"] = {"rows": rows, "holes": holes}
    a, b, m, cap = plan["product"]
    return {"scope": plan, "survey": survey, "examples": examples,
            "product": enumerate_rows(a * b, m, cap=cap)[0],
            "extra": [enumerate_rows(n, e, cap=k)[0] for n, e, k in plan["extra"]]}


def check_claims(data):
    failures = {name: [] for name in ("concave", "monotone", "center", "pure", "cover")}
    totals = [0] * 5
    small_index = 0
    for key, rows in data["survey"].items():
        n, m = map(int, key.split("/"))
        totals[0] += 1
        if m <= 10:
            small_index += 1
            if len(rows) > 5:
                raise ValueError("four-term saturation at small index")
        for k, row in enumerate(rows):
            totals[1] += 1
            totals[2] += k + 1
            totals[3] += k // 2
            totals[4] += max(0, k - 1)
            slopes = [y - x for x, y in zip(row, row[1:])]
            checks = {
                "concave": slopes == sorted(slopes, reverse=True),
                "monotone": all(x >= 0 for x in slopes[:k // 2]),
                "center": row[k // 2] == max(row),
                "pure": row[0] == min(row),
                "cover": max(row) < n or row[k // 2] == n,
            }
            for name, ok in checks.items():
                if not ok:
                    failures[name].append((n, m, k))
    if totals != [3731, 19667, 86107, 28896, 50504] or small_index != 1216:
        raise ValueError("survey size")
    if [(len(v), min(v)[0]) for v in failures.values()] != [
        (10, 2281), (9, 2281), (9, 2281), (1, 7669), (3, 7193)
    ]:
        raise ValueError("first failure or frequency")
    if data["product"][2:] != [[358006, 452255, 358006], [471917] * 4]:
        raise ValueError("incompatible local optima")
    if data["examples"]["13171/2634"]["rows"][14][4:8] != [13171, 13166, 13171, 13171]:
        raise ValueError("disconnected saturated splits")
    # Third calculation for two-term examples: x^d labels H-cosets.
    for n, d, plus, diff in [(7669, 213, {5027}, {1019, 6650}),
                              (16273, 339, set(), {1419, 14854})]:
        labels = {pow(x, d, n) for x in range(1, n)}
        h = {x for x in range(1, n) if pow(x, d, n) == 1}
        if labels - {1} - {pow(1 + t, d, n) for t in h} != plus:
            raise ValueError("sum labels")
        if labels - {1, n - 1} - {pow(1 - t, d, n) for t in h} != diff:
            raise ValueError("difference labels")


if __name__ == "__main__":
    signal.alarm(240)
    resource.setrlimit(resource.RLIMIT_AS, (512 << 20, 512 << 20))
    config = json.loads(Path(__file__).with_name("plan.json").read_bytes())
    result = expected(config)
    check_claims(result)
    name = "profiles.json"
    if sys.argv[1:] == ["--expected"]:
        print(json.dumps({name: result}))
    else:
        raw = (Path("generated") / name).read_bytes()
        if json.dumps(json.loads(raw), sort_keys=True) != json.dumps(result, sort_keys=True):
            raise ValueError("profile or certificate disagreement")
        print(json.dumps({name: sha256(raw).hexdigest()}))
