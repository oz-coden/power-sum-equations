"""Cross-check by direct cubes, sums of two squares and modular enumeration."""

import csv
import json
import resource
import signal
import sys
from hashlib import sha256
from math import isqrt
from pathlib import Path


def direct(limit):
    # Mod 8 and 9 force a,b = 5 mod 6. Mod 54 then forces a+b = -2 mod 18.
    squares = {6*z*z % 54 for z in range(54)}
    if any((a**3+b**3+2) % 54 in squares and (a+b+2) % 18
           for a in range(5, 54, 6) for b in range(5, 54, 6)):
        raise ValueError("invalid progression")
    cubes = [i*i*i for i in range(2*limit+1)]
    out = []
    for a in range(5, limit+1, 6):
        offset = cubes[a]+2
        for b in range(a + (-2*a-2) % 18, 2*limit-a+1, 18):
            total = offset+cubes[b]
            z = isqrt(total//6)
            if z > b and 6*z*z == total:
                if (z+1)**3 - cubes[a] - cubes[b] - (z-1)**3 != 4:
                    raise ValueError("four-cube identity")
                out.append([a, b, z])
    return out


def two_squares(t):
    return any(isqrt(t-i*i)**2 == t-i*i for i in range(isqrt(t//2)+1))


def local_sums(limit):
    # Direct modular square roots and representations, without prime factorization.
    return [n for n in range(35, limit+1, 36)
            if two_squares(n+1) and any((r*r-3) % n == 0 for r in range(n))
            and two_squares((n*n-n+1)//3)]


def residues(q):
    return [a for a in range(q) if any(
        (a*a*a+b*b*b+2-6*z*z) % q == 0 for b in range(q) for z in range(q))]


def expected(plan):
    limit = plan["max_n"]
    if 6*(max(plan["heights"])-1)**2 >= 2*(limit+1)**3 + 2:
        raise ValueError("height table outside coverage")
    pts = direct(limit)
    allowed = local_sums(limit)
    if any((a+b)//2 not in allowed for a, b, z in pts):
        raise ValueError("local criterion excludes a point")
    return {"scope": plan, "points": pts, "local_n": allowed,
            "counts": [len([p for p in pts if p[2] < h]) for h in plan["heights"]],
            "local_a": {str(q): residues(q) for q in plan["local_moduli"]}}


def check_table(points):
    with Path(__file__).with_name("points.csv").open() as f:
        data = csv.reader(f)
        if next(data) != ["H", "n", "m", "a", "b", "z"]:
            raise ValueError("headings")
        rows = [list(map(int, row)) for row in data]
    if rows != sorted([z+1, (a+b)//2, (b-a)//2, a, b, z] for a, b, z in points):
        raise ValueError("published table")


if __name__ == "__main__":
    signal.alarm(120)
    resource.setrlimit(resource.RLIMIT_AS, (512 << 20, 512 << 20))
    config = json.loads(Path(__file__).with_name("plan.json").read_bytes())
    result = expected(config)
    name = "points.json"
    if sys.argv[1:] == ["--expected"]:
        print(json.dumps({name: result}))
    else:
        check_table(result["points"])
        raw = (Path("generated") / name).read_bytes()
        if json.dumps(json.loads(raw), sort_keys=True) != json.dumps(result, sort_keys=True):
            raise ValueError("disagreement with direct enumeration")
        print(json.dumps({name: sha256(raw).hexdigest()}))
