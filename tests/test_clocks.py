import unittest

from lab.calibration import check, contains


class Clocks(unittest.TestCase):
    def report(self):
        def generation(t):
            return dict(generation=dict(wall_seconds=t))

        steps = [
            dict(result=generation(0.1), wall_seconds=0.25),
            dict(result=dict(wall_seconds=0.2), wall_seconds=0.25),
            dict(result=generation(55), wall_seconds=55),
            dict(result=dict(wall_seconds=4), wall_seconds=4.5, command=["", "", "", "", "4.4"]),
        ]
        return dict(
            status="PASS",
            measurements=steps,
            joint_wall_seconds=60,
            calibration=dict(
                generation=steps[0]["result"]["generation"],
                independent_check=steps[1]["result"],
                active_wall_seconds=0.5,
                projected_main_seconds_with_1_5_margin_plus_signed_reserve=38.0,
            ),
        )

    def test_interval_types(self):
        contains(0.3, 0.1, 0.2)
        for overlap in [0.75, 0.8]:
            contains(1, overlap)
        for values in [
            (1, 0.75, 0.8),
            (1, 1.000001),
            (1, -1),
            (1, True),
            (1, "0"),
            (float("inf"), 0),
            (1, float("nan")),
        ]:
            with self.subTest(values=values), self.assertRaises(ValueError):
                contains(*values)

    def test_remaining(self):
        check("r3-001", self.report(), 60)
        for bad in ["4.399", "4.401", "nan", "inf", "-1"]:
            report = self.report()
            report["measurements"][3]["command"][4] = bad
            with self.assertRaises(ValueError):
                check("r3-001", report, 61)

    def test_nested(self):
        for index, seconds in [(0, 0.3), (2, 55.0000000001), (2, 56)]:
            report = self.report()
            report["measurements"][index]["result"]["generation"]["wall_seconds"] = seconds
            with self.assertRaises(ValueError):
                check("r3-001", report)
        with self.assertRaises(ValueError):
            check("r3-001", self.report(), 59.9)
        with self.assertRaises(ValueError):
            check("r3-001", dict(self.report(), complete=False))

    def test_serial_measurements(self):
        from lab.observations import clocks, comparison_clocks

        log = {
            "measurements": {k: dict(wall_seconds=0.25, seconds_cap=10) for k in ("a", "b", "c")}
        }
        clocks(log, 0.75)
        with self.assertRaises(ValueError):
            clocks(log, 0.74)
        row = dict(
            cpu_ns="9000000000",
            generation_ns="1",
            certificate_check_ns="2",
            baseline_exact_search_ns="3",
            filter_and_exact_checks_ns="4",
        )
        doc = dict(logical_cpus=1, rows=[row], application_order=[dict(nanoseconds="1000000000")])
        comparison_clocks(doc, 1.00000001)
        with self.assertRaises(ValueError):
            comparison_clocks(doc, 1)

    def test_shared_conditions(self):
        import gzip
        import tempfile
        from pathlib import Path

        from lab.observations import table_clocks

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            for table in ("inverse-validation", "easy-controls"):
                (root / (table + ".csv.gz")).write_bytes(gzip.compress(b"id\n1\n"))
                (root / (table + ".jsonl.gz")).write_bytes(gzip.compress(b'{"id":1}\n'))
            fields = b"subject,search_seconds,total_seconds,condition_generation_seconds,condition_check_seconds\n"
            (root / "cost-validation.csv.gz").write_bytes(
                gzip.compress(fields + 2 * b"1,1,4,1,2\n")
            )
            row = b'{"subject":1,"search_seconds":1,"total_seconds":4,"condition_generation_seconds":1,"condition_check_seconds":2}\n'
            (root / "cost-validation.jsonl.gz").write_bytes(gzip.compress(2 * row))
            table_clocks(root, "phase-4", 5)
            with self.assertRaises(ValueError):
                table_clocks(root, "phase-4", 4.9)
            (root / "cost-validation.csv.gz").write_bytes(
                gzip.compress(fields + 2 * b"1,1,5,1,2\n")
            )
            with self.assertRaisesRegex(ValueError, "CSV clock"):
                table_clocks(root, "phase-4", 6)
            (root / "cost-validation.jsonl.gz").write_bytes(
                gzip.compress(2 * row.replace(b":4,", b":5,"))
            )
            with self.assertRaisesRegex(ValueError, "benchmark sum"):
                table_clocks(root, "phase-4", 6)
