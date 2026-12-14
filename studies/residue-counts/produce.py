"""Count ordered representations locally, then take the CRT product."""

import json
import resource
import signal
from collections import Counter
from math import prod
from pathlib import Path


def factors(n):
    divisor = 2
    while n > 1:
        power = 1
        while n % divisor == 0:
            power *= divisor
            n //= divisor
        if power > 1:
            yield divisor, power
        divisor += 1


def extend(vector, weights):
    n = len(vector)
    result = [0] * n
    for x, count in enumerate(vector):
        if count:
            for y, mass in weights.items():
                result[(x + y) % n] += count * mass
    return result


def distributions(n, m, k, mode, step=1):
    weights = Counter(pow(x, m, n) for x in range(0, n, step))
    if mode == "R":
        weights = Counter(weights.keys())
    sums = [[1] + [0] * (n - 1)]
    for _ in range(k):
        sums.append(extend(sums[-1], weights))
    return [extend(sums[p], {-x: v for x, v in enumerate(sums[k - p]) if v}) for p in range(k + 1)]


def combine(n, k, components):
    return [
        [prod(table[p][c % len(table[p])] for table in components) for c in range(n)]
        for p in range(k + 1)
    ]


def generate(plan):
    output = {}
    for n, m, k in plan["examples"] + plan["confirmation"]:
        for mode in ("B", "R"):
            tables = [distributions(t, m, k, mode) for _, t in factors(n)]
            output[f"{mode}/{n}/{m}/{k}"] = combine(n, k, tables)
    for n, m, k in plan["restrictions"]:
        if k != 2 or m < 1:
            raise ValueError("diagonal subtraction requires two terms and positive degree")
        primitive, full = [], []
        for prime, t in factors(n):
            all_rows = distributions(t, m, k, "B")
            excluded = distributions(t, m, k, "B", prime)
            full.append(all_rows)
            primitive.append(
                [
                    [x - y for x, y in zip(a, b, strict=True)]
                    for a, b in zip(all_rows, excluded, strict=True)
                ]
            )
        output[f"primitive/{n}/{m}/{k}"] = combine(n, k, primitive)
        # Equality in the whole ring removes one pair per base only for (+,-).
        off = combine(n, k, full)
        off[1][0] -= n
        output[f"off/{n}/{m}/{k}"] = off
    return output


if __name__ == "__main__":
    signal.alarm(120)
    resource.setrlimit(resource.RLIMIT_AS, (512 << 20, 512 << 20))
    plan = json.loads(Path(__file__).with_name("plan.json").read_bytes())
    out = Path("generated")
    out.mkdir()
    (out / "counts.json").write_text(json.dumps(generate(plan)) + "\n")
