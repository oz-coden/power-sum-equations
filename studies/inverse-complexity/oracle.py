"""Independent exhaustive oracle. No search tables or pruning."""

import json
import resource
import signal
import sys
from collections import Counter
from hashlib import sha256
from itertools import product
from pathlib import Path


def sums(m, p, q, h):
    terms = [x**m for x in range(h + 1)]
    for z in product(*([terms] * p + [[-v for v in terms]] * q)):
        yield sum(z)


def traversal(leaves, width, target, ranked):
    # Sort complete modular hits by their path. Each expanded internal
    # prefix is shared by exactly the leaves beginning with that prefix.
    def prefixes(z):
        return [z[:i] for i in range(1, len(z) + 1)]

    if ranked:
        mass = Counter(u for z, _ in leaves for u in prefixes(z))
        leaves = sorted(leaves, key=lambda pair: [(-mass[u], u[-1]) for u in prefixes(pair[0])])
    seen = set()
    for index, (z, value) in enumerate(leaves, 1):
        seen.update(z[:i] for i in range(len(z)))
        if value == target:
            return [z, index, width * len(seen)]
    return [None, len(leaves), width * len(seen)]


def integer(case):
    m, p, q, h, n, targets = case
    buckets = {c % n: [] for c in targets}
    for z, value in zip(product(range(h + 1), repeat=p + q), sums(m, p, q, h), strict=True):
        if value % n in buckets:
            buckets[value % n].append((z, value))
    records = []
    for c in targets:
        leaves = buckets[c % n]
        records.append([
            sum(value == c for _, value in leaves),
            len(leaves),
            traversal(leaves, h + 1, c, False),
            traversal(leaves, h + 1, c, True),
        ])
    return records


def distribution(case):
    n, m, p, q, h = case[:5]
    counts = [0] * n
    for value in sums(m, p, q, h):
        counts[value % n] += 1
    return counts


def trials(case):
    d = distribution(case)
    total = sum(d)
    # Count failures by the size of the complement of each fiber.
    return [
        d,
        len(d) - d.count(0),
        total**2 - sum(x * (total - x) for x in d),
        total**3 - sum(x * (total - x) ** 2 for x in d),
    ]


def enumerate_boxes():
    for h in range(6):
        for k in range(1, 6):
            for m in range(1, 11):
                if any(x**m <= k * (x - 1) ** m for x in range(1, h + 1)):
                    continue
                for p in range(k + 1):
                    answers = {}
                    for z in product(range(h + 1), repeat=k):
                        c = sum(x**m for x in z[:p]) - sum(x**m for x in z[p:])
                        count, height = answers.get(c, (0, h))
                        answers[c] = count + 1, min(height, max(z))
                    yield [[c, *answers[c]] for c in sorted(answers)]


if __name__ == "__main__":
    signal.alarm(120)
    resource.setrlimit(resource.RLIMIT_AS, (512 << 20, 512 << 20))
    plan = json.loads(Path(__file__).with_name("plan.json").read_bytes())
    expected = {
        "integer": [integer(c) for c in plan["examples"] + plan["confirmation"]],
        "modular": [trials(c) for c in plan["modular"]],
        "dominance": list(enumerate_boxes()),
        "profiles": [distribution(c) for c in plan["profiles"]],
    }
    name = "inverse.json"
    if sys.argv[1:] == ["--expected"]:
        print(json.dumps({name: expected}))
    else:
        raw = (Path("generated") / name).read_bytes()
        if json.dumps(json.loads(raw), sort_keys=True) != json.dumps(expected, sort_keys=True):
            raise ValueError("disagreement with ordered enumeration")
        print(json.dumps({name: sha256(raw).hexdigest()}))
