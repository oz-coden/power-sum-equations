"""Exact ordered counts, search costs and finite inversion probabilities."""

import json
import resource
import signal
import sys
import tracemalloc
from bisect import bisect_left
from collections import Counter
from itertools import product
from math import comb, gcd, prod
from pathlib import Path
from statistics import median
from time import perf_counter_ns


def dominant(m, p, q, h, target):
    """Decode net digits, then interleave common pairs by their base."""
    residual = target
    digits = []
    work = 0
    for t in range(h, 0, -1):
        unit, lower = t**m, (t - 1) ** m
        d = (residual + q * lower) // unit
        residual -= d * unit
        work += 1
        if not (-q <= d <= p and -q * lower <= residual <= p * lower):
            return (0, None), work
        digits.append((t, d))
    if residual:
        return (0, None), work
    digits.append((0, p - q - sum(d for _, d in digits)))
    pairs = p - sum(max(0, d) for _, d in digits)
    if pairs < 0:
        return (0, None), work
    heights = [t for t, d in digits if d]
    ways = [1] + [0] * pairs
    a = b = 0
    for _, d in digits:
        u, v = max(d, 0), max(-d, 0)
        new = [0] * (pairs + 1)
        for i, count in enumerate(ways):
            for j in range(pairs + 1 - i):
                new[i + j] += count * comb(a + i + u + j, u + j) * comb(b + i + v + j, v + j)
                work += 1
        ways = new
        a += u
        b += v
    return (ways[-1], max(heights, default=0)), work


def suffix(columns, n):
    """All suffix distributions, including the empty suffix."""
    rows = [Counter({0: 1})]
    work = 0
    for col in reversed(columns):
        row = Counter()
        weights = Counter(x % n for x in col)
        for a, size in rows[-1].items():
            for b, mult in weights.items():
                row[(a + b) % n] += size * mult
                work += 1
        rows.append(row)
    return rows[::-1], work


def search(cols, rows, n, target, method):
    """Count every hit or stop at the first. Charge all scored children."""
    edges = leaves = hits = 0
    path = []

    def visit(i, need):
        nonlocal edges, leaves, hits
        if i == len(cols):
            leaves += 1
            hits += int(need == 0)
            return need == 0 and method != "sieve"
        children = []
        for x, w in enumerate(cols[i]):
            edges += 1
            mass = rows[i + 1][(need - w) % n]
            if mass:
                children.append((mass, x, w))
        if method == "rank":
            children.sort(key=lambda item: -item[0])
        for _, x, w in children:
            path.append(x)
            if visit(i + 1, need - w):
                return True
            path.pop()
        return False

    found = rows[0][target % n] > 0 and visit(0, target)
    del visit
    if method == "sieve":
        return hits, leaves, edges
    return tuple(path) if found else None, leaves, edges


def prepare(case, method):
    """Return query function, power evaluations and method-specific build work."""
    m, p, q, h, n, _ = case
    k, width = p + q, h + 1
    if method == "digits":
        if h and h**m <= k * (h - 1) ** m:
            raise ValueError("dominance does not hold")

        def digits(c):
            (count, _), work = dominant(m, p, q, h, c)
            return count, 0, work

        return digits, 2 if h else 0, 0

    pos = tuple(x**m for x in range(width))
    neg = tuple(-x for x in pos)
    cols = [pos] * p + [neg] * q
    if method == "direct":
        size = width**k

        def direct(c):
            return sum(sum(z) == c for z in product(*cols)), size, k * size

        return direct, width, 0
    if method == "half":
        mid = k // 2
        left = Counter(map(sum, product(*cols[:mid])))
        size = width ** (k - mid)

        def half(c):
            return sum(left[c - sum(z)] for z in product(*cols[mid:])), size, (k - mid + 2) * size

        return half, width, (mid + 1) * width**mid
    if method == "root":
        size = width ** (k - 1)
        sign = 1 if p == k else -1

        def root(c):
            hits = 0
            for z in product(*cols[:-1]):
                need = sign * (c - sum(z))
                i = bisect_left(pos, need)
                hits += int(i < width and pos[i] == need)
            return hits, size, size * k

        return root, width, 0
    if method == "dp":
        work = 0
        sums = Counter({0: 1})
        for col in cols:
            new = Counter()
            for a, count in sums.items():
                for b in col:
                    new[a + b] += count
                    work += 1
            sums = new

        def dp(c):
            return sums[c], 0, 1

        return dp, width, work
    if method in ("sieve", "asc", "rank"):
        rows, work = suffix(cols, n)

        def dfs(c):
            return search(cols, rows, n, c, method)

        return dfs, width, work
    raise ValueError(method)


def methods(case):
    m, p, q, h, _, _ = case
    yield from ("direct", "half", "root", "dp", "sieve", "asc", "rank")
    if not h or h**m > (p + q) * (h - 1) ** m:
        yield "digits"


def counts(case):
    m, p, q, h, _, targets = case
    answers = {}
    for method in methods(case):
        query, _, _ = prepare(case, method)
        for c in targets:
            answer, leaves, edges = query(c)
            if method == "direct":
                answers[c] = [answer]
            elif method in ("asc", "rank"):
                if answer is not None:
                    if len(answer) != p + q or not all(0 <= x <= h for x in answer):
                        raise ValueError("outside box")
                    if sum(x**m for x in answer[:p]) - sum(x**m for x in answer[p:]) != c:
                        raise ValueError("invalid witness")
                if (answer is not None) != bool(answers[c][0]):
                    raise ValueError("wrong decision")
                answers[c].append([answer, leaves, edges])
            elif answer != answers[c][0]:
                raise ValueError((method, case, c))
            if method == "sieve":
                answers[c].append(leaves)
    return [answers[c] for c in targets]


def spectra(case):
    n, m, p, q, h = case
    powers = [pow(x, m, n) for x in range(h + 1)]
    rows, _ = suffix([powers] * p + [[-x for x in powers]] * q, n)
    d = [rows[0][i] for i in range(n)]
    total = (h + 1) ** (p + q)
    if sum(d) != total:
        raise ValueError("mass")
    second = sum(x**2 for x in d)
    return [d, sum(x > 0 for x in d), second, 2 * total * second - sum(x**3 for x in d)]


def histogram(case, method):
    n, m, p, q, h, factors = case
    if h != n - 1 or prod(factors) != n or any(gcd(a, n // a) > 1 for a in factors):
        raise ValueError("expected complete CRT box")

    def columns(mod):
        powers = tuple(pow(x, m, mod) for x in range(mod))
        return [powers] * p + [tuple(-x for x in powers)] * q

    if method == "tuples":
        row = [0] * n
        for z in product(*columns(n)):
            row[sum(z) % n] += 1
        return row, n, n ** (p + q), 0
    mods = factors if method == "crt" else [n]
    work = 0
    parts = []
    for mod in mods:
        rows, steps = suffix(columns(mod), mod)
        parts.append(rows[0])
        work += steps
    if method == "cyclic":
        return [parts[0][i] for i in range(n)], n, work, 0
    row = [prod(a[i % b] for a, b in zip(parts, mods, strict=True)) for i in range(n)]
    return row, sum(mods), work, n * len(mods)


def profiles(cases, bench):
    results = []
    if bench:
        print("N,method,powers,tuples_or_updates,crt_factors_read,total_ns,peak_bytes")
    for case in cases:
        reference = histogram(case, "tuples")[0]
        results.append(reference)
        for method in ("tuples", "cyclic", "crt"):
            if histogram(case, method)[0] != reference:
                raise ValueError((case, method))
            if bench:
                times = []
                for _ in range(3):
                    start = perf_counter_ns()
                    data = histogram(case, method)
                    times.append(perf_counter_ns() - start)
                    if data[0] != reference:
                        raise ValueError("timed output")
                tracemalloc.start()
                data = histogram(case, method)
                peak = tracemalloc.get_traced_memory()[1]
                tracemalloc.stop()
                if data[0] != reference:
                    raise ValueError("traced output")
                print(case[0], method, *data[1:], median(times), peak, sep=",")
    return results


def grid():
    for h, k, m in product(range(6), range(1, 6), range(1, 11)):
        if h and h**m <= k * (h - 1) ** m:
            continue
        for p in range(k + 1):
            q = k - p
            powers = [x**m for x in range(h + 1)]
            values = {0}
            for sign in [1] * p + [-1] * q:
                values = {a + sign * x for a in values for x in powers}
            data = [[c, *dominant(m, p, q, h, c)[0]] for c in sorted(values)]
            if sum(count for _, count, _ in data) != (h + 1) ** k:
                raise ValueError("dominance mass")
            yield data


def run_batch(case, method):
    start = perf_counter_ns()
    query, powers, build = prepare(case, method)
    ready = perf_counter_ns()
    results = [query(c) for c in case[-1]]
    end = perf_counter_ns()
    return ready - start, end - ready, powers, build, results


def measure(cases):
    print("row,method,powers,build,visits,query_work,within100,prep_ns,batch_ns,peak_bytes")
    for line, case in enumerate(cases, 1):
        for method in methods(case):
            runs = [run_batch(case, method) for _ in range(3)]
            tracemalloc.start()
            traced = run_batch(case, method)
            peak = tracemalloc.get_traced_memory()[1]
            tracemalloc.stop()
            if any(run[2:] != traced[2:] for run in runs):
                raise ValueError("unstable answers or costs")
            _, _, powers, build, results = traced
            visits = sum(r[1] for r in results)
            ops = sum(r[2] for r in results)
            wins = ""
            if method in ("asc", "rank"):
                wins = sum(z is not None and steps <= 100 for z, _, steps in results)
            prep, batch = (median(r[i] for r in runs) for i in (0, 1))
            print(line, method, powers, build, visits, ops, wins, prep, batch, peak, sep=",")


if __name__ == "__main__":
    signal.alarm(120)
    resource.setrlimit(resource.RLIMIT_AS, (512 << 20, 512 << 20))
    plan = json.loads(Path(__file__).with_name("plan.json").read_bytes())
    if sys.argv[1:] == ["--profiles"]:
        profiles(plan["profiles"], True)
        sys.exit(0)
    cases = plan["examples"] + plan["confirmation"]
    integers = [counts(case) for case in cases]
    if sys.argv[1:] == ["--bench"]:
        measure(cases)
    else:
        result = {
            "integer": integers,
            "modular": [spectra(c) for c in plan["modular"]],
            "dominance": list(grid()),
            "profiles": profiles(plan["profiles"], False),
        }
        out = Path("generated")
        out.mkdir()
        (out / "inverse.json").write_text(json.dumps(result) + "\n")
