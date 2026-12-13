"""Cross-record and physical constraints independent of receipt digests."""

import gzip
import io
import math
import unittest
import zipfile

from lab import calibration, observations, transfers
from lab.archive import digest
from lab.products import pilot_size


class Relations(unittest.TestCase):
    def test_compressed_envelope(self):
        raw = b'{"n":1}\n' * 1000
        csv = b"n\n" + b"1\n" * 1000
        data, table = gzip.compress(raw, mtime=0), gzip.compress(csv, mtime=0)
        entry = dict(
            fields=["n"],
            rows=1000,
            bytes=len(raw),
            compressed_bytes=len(data),
            sha256=digest(raw),
            csv_sha256=digest(csv),
        )
        transfers.descriptor(entry, data, table)
        other = gzip.compress(raw, compresslevel=1, mtime=0)
        self.assertNotEqual(len(other), len(data))
        with self.assertRaisesRegex(ValueError, "compressed bytes"):
            transfers.descriptor(entry, other, table)
        transfers.descriptor(dict(entry, compressed_bytes=len(other)), other, table)
        for k, v in [
            ("rows", 999),
            ("rows", True),
            ("bytes", 1),
            ("compressed_bytes", 1),
            ("sha256", digest(data)),
            ("csv_sha256", digest(table)),
            ("fields", ["other"]),
        ]:
            with self.subTest(field=k), self.assertRaises(ValueError):
                transfers.descriptor(entry | {k: v}, data, table)

    def test_rebound_lengths(self):
        exports = transfers.original_exports()
        self.assertEqual(22 + sum(76 + 2 * len(k.encode()) for k in exports), 414)
        for level in (0, 1, 9):
            members = exports | {"追加.json": b"{}"}
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=level) as z:
                for name, data in members.items():
                    z.writestr(name, data)
            self.assertLessEqual(transfers.zip_floor(members), len(buf.getvalue()))
        self.assertGreater(transfers.zip_floor(exports), 414)

    def test_bound_types(self):
        for v in [False, None, -1, 0, 1, 83, 50000001]:
            self.assertFalse(pilot_size(v))
        for v in [84, 50000000]:
            self.assertTrue(pilot_size(v))

    def test_generation_copy(self):
        base = dict(wall_seconds=1.0, max_rss_kib=1780)
        for v in [base, dict(wall_seconds=55.0, max_rss_kib=524288)]:
            calibration.generation({"generation": v}, dict(v, status="PASS"))
        for key, value in [
            ("wall_seconds", 1),
            ("wall_seconds", 0.125),
            ("max_rss_kib", 1781),
            ("max_rss_kib", 1780.0),
        ]:
            with (
                self.subTest(key=key, value=value),
                self.assertRaisesRegex(ValueError, "generation copy"),
            ):
                calibration.generation({"generation": base}, {**base, key: value})
        for k, v in [
            ("wall_seconds", math.nextafter(55, math.inf)),
            ("max_rss_kib", 524289),
            ("max_rss_kib", True),
            ("wall_seconds", math.nan),
        ]:
            both = base | {k: v}
            with self.subTest(field=k), self.assertRaises(ValueError):
                calibration.generation({"generation": both}, both)

    def test_restart(self):
        def run(inner, outer=1):
            observations.restart_clocks(
                dict(observations=[dict(elapsed_seconds=0.5, checkpoint_seconds=inner)] * 2), outer
            )

        run(0.5)
        run(0.5 + 5e-10)
        with self.assertRaises(ValueError):
            run(0.4, 0.99)
        for v in (400, 0.5 + 2e-9, True, -0.001, None, math.nan, math.inf):
            with self.subTest(value=v), self.assertRaises(ValueError):
                run(v)

    def test_historical_restart(self):
        result = dict(status="PASS", resumes=1, complete=True)
        demo = dict(observations=[dict(elapsed_seconds=0.4, checkpoint_seconds=0.1)])
        report = dict(
            checks=[
                dict(
                    command=["experiments/phase3_restart_demo.py", "--output", "/tmp/restart.json"],
                    result=result,
                    wall_seconds=0.5,
                )
            ],
            restart_demo=demo,
        )
        observations.historical_clocks(report, 1)
        demo["observations"][0]["checkpoint_seconds"] = 0.41
        with self.assertRaisesRegex(ValueError, "clock containment"):
            observations.historical_clocks(report, 1)

    def test_checker_resources(self):
        for name, cap in [
            ("verification.phase4_research_checker", 180),
            ("verification.recurrence_supplement4", 90),
            ("verification/r3_002_checker.py", 60),
        ]:
            observations.checker_limits([name], dict(wall_seconds=cap))
            with self.assertRaises(ValueError):
                observations.checker_limits([name], dict(wall_seconds=cap + 1))
        for value in (524289, False, 2.5, -1):
            with self.assertRaises(ValueError):
                observations.checker_limits([], dict(rss_kib=value))

    def test_overlapping_cpu_and_rss(self):
        step = dict(seconds=1, cpu=3, rss_bytes=4096)
        observations.process_metrics(dict(cpu_seconds=2, maximum_rss_kib=4), step)
        for change in (dict(cpu_seconds=4), dict(max_rss_kib=5), dict(stage=dict(max_rss_kib=5))):
            with self.assertRaises(ValueError):
                observations.process_metrics(change, step)
        observations.test_duration("Ran 3 tests in 1.000s", 0.9996)
        with self.assertRaises(ValueError):
            observations.test_duration("Ran 3 tests in 1.000s", 0.9994)
