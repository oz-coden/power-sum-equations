#!/usr/bin/env python3
"""Second arithmetic path: multiply repeatedly, do not import the primary checker.

This is a computational cross-check by the same author, not an independent audit.
"""
import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def repeated_power(base, exponent):
    result = 1
    for _ in range(exponent):
        result *= base
    return result


def main():
    count = 0
    with (ROOT / "datasets/known-solutions.csv").open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            n, target = int(row["n"]), int(row["c"])
            x = [int(v) for v in json.loads(row["x_json"])]
            y = [int(v) for v in json.loads(row["y_json"])]
            accumulator = 0
            divisor = 0
            for sign, seq in [(1, x), (-1, y)]:
                for base in seq:
                    accumulator += sign * repeated_power(base, n)
                    divisor = math.gcd(divisor, base)
            if accumulator != target:
                raise RuntimeError(f"Identity fails: {row['solution_id']}")
            if x + y:
                if (divisor == 1) != (row["primitive"] == "true"):
                    raise RuntimeError(f"Gcd mismatch: {row['solution_id']}")
            count += 1
    print(json.dumps({"status": "PASS", "solutions": count, "method": "repeated multiplication"}))


if __name__ == "__main__":
    main()
