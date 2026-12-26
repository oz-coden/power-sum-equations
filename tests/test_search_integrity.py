"""Search and stored-table regressions using independent enumeration and changed cells."""

import gzip
import json
import unittest
from itertools import product
from types import SimpleNamespace

from foundation.oracle.search_checker import check
from lab.core import digest
from lab.integrity import check_cells, compare
from src.powersum import Equation, Subject
from src.powersum.search import ALGORITHMS, Limits, solve
from src.powersum.v2 import reference_solutions


class Search(unittest.TestCase):
    def test_small_shards_at_large_height(self):
        height = 10**20
        s = Subject(Equation(1, 1, 0, 99), height)
        for algorithm in ALGORITHMS:
            r = solve(s, algorithm, bounds=[(99, 99)], limits=Limits(work=5, entries=2))
            self.assertEqual(r["solutions"], [[["99"], []]])
            self.assertTrue(r["complete"])
            check(r, s.to_dict(), [[99, 99]])
            empty = Subject(Equation(2, 1, 1), height)
            bounds = [[1, 0], [0, height]]
            r = solve(empty, algorithm, bounds=bounds)
            check(r, empty.to_dict(), bounds)
            self.assertEqual(r["existence"], "no")
        self.assertEqual(reference_solutions(Equation(1, 0, 0), height), {((), ())})

    def test_unequal_bounds_and_duplicate_values(self):
        intervals = [(-1, 0), (0, 0), (1, 1), (-1, 1), (0, 1)]
        for quotient in ("ordered", "side", "storage"):
            # All tuples satisfy the equation, so a missing permutation is observable.
            s = Subject(Equation(0, 2, 2, 0, "integer"), 1, quotient)
            for bounds in product(intervals, repeat=4):
                expected = solve(s, "direct", bounds=bounds)
                actual = solve(s, "symmetric", bounds=bounds)
                self.assertTrue(actual["complete"])
                self.assertEqual(expected["solutions"], actual["solutions"], (quotient, bounds))
                check(actual, s.to_dict(), expected["bounds"])
        s = Subject(Equation(0, 4, 0, 4), 10**20)
        bounds = [[2, 4], [0, 2], [1, 2], [0, 1]]
        r = solve(s, "symmetric", bounds=bounds)
        self.assertEqual(len(r["solutions"]), 36)
        check(r, s.to_dict(), bounds)

    def test_inconsistent_accounting(self):
        s = Subject(Equation(2, 1, 1), 2)
        for method in ALGORITHMS:
            r = solve(s, method)
            check(r, s.to_dict(), r["bounds"])
            with self.assertRaisesRegex(ValueError, "Examined"):
                check(
                    r | dict(examined="0", excluded_without_equation_evaluation="9"),
                    s.to_dict(),
                    r["bounds"],
                )
        r = solve(s, "direct")
        with self.assertRaisesRegex(ValueError, "Direct coverage"):
            check(
                r | dict(examined="8", work="8", excluded_without_equation_evaluation="1"),
                s.to_dict(),
                r["bounds"],
            )
        r = solve(s, limits=Limits(work=1))
        with self.assertRaisesRegex(ValueError, "Partial"):
            check(r | dict(excluded_without_equation_evaluation="0"), s.to_dict(), r["bounds"])


class StoredTables(unittest.TestCase):
    def test_compare_rejects_cell_changes_without_csv_hash(self):
        body = b'{"residue_count":1}\n'
        item = dict(
            id="single",
            path="x.jsonl.gz",
            csv="x.csv.gz",
            sha256=digest(body),
            rows=1,
            fields=["residue_count"],
        )
        for group in ("datasets", "image_pools", "auxiliary_pools"):
            prefix = "datasets/phase-3/"
            data = {
                prefix + "manifest.json": json.dumps({group: [item]}).encode(),
                prefix + "x.jsonl.gz": gzip.compress(body),
                prefix + "x.csv.gz": gzip.compress(b"residue_count\n1\n"),
            }
            reg = SimpleNamespace(files=data, owners={}, get=lambda _sid, key, data=data: data[key])
            summary = compare(reg)
            self.assertEqual(summary["primary_rows"], int(group == "datasets"))
            self.assertEqual(summary["auxiliary_rows"], int(group != "datasets"))
            data[prefix + "x.csv.gz"] = gzip.compress(b"residue_count\n2\n")
            with self.assertRaisesRegex(ValueError, "residue_count"):
                compare(reg)

    def test_nested_cells_and_missing_fields(self):
        row = {"b": True, "n": None, "values": {"a": [True], "b": 2}}
        cells = {"b": "true", "n": "null", "missing": "", "values": '{"b":2,"a":[true]}'}
        check_cells("r3-001", "fixture", [row], [cells])
        check_cells("phase-4", "fixture", [row], [cells | dict(b="True", n="")])
        for change in [
            dict(missing="null"),
            dict(values='{"b":2,"a":[1]}'),
            dict(b="True"),
            dict(n=""),
        ]:
            with self.assertRaises(ValueError):
                check_cells("r3-001", "fixture", [row], [cells | change])
