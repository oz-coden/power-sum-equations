"""Cross-record and physical constraints independent of receipt digests."""

import gzip
import math
import unittest
import zipfile

from lab import calibration, observations, transfers
from lab.core import digest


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

    def test_reader_limit(self):
        import inspect
        import tempfile
        from pathlib import Path

        from lab.strict import read_zip_members

        limit = inspect.signature(read_zip_members).parameters["max_archive_bytes"].default
        self.assertEqual(observations.EXPORT_LIMIT, limit)
        exports = transfers.original_exports()
        filename = next(iter(exports))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "fixture-payloads.zip"
            cases = []
            with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
                for i in range(58):
                    z.writestr(f"37/{i}/{filename}", b"changed")
                    cases.append(
                        dict(
                            P=37,
                            kind=str(i),
                            filename=filename,
                            accepted=False,
                            semantic_rejection=True,
                            artifact_hash_rebound={"bytes": 1000, "sha256": "a" * 64},
                        )
                    )
            report = dict(cases=cases, rebound_rejections=len(cases))
            for size in (limit - 1, limit):
                cases[0]["artifact_hash_rebound"]["bytes"] = size
                observations.fixtures(report, path)
            for size in (limit + 1, 0, False):
                cases[0]["artifact_hash_rebound"]["bytes"] = size
                with self.assertRaisesRegex(ValueError, "temporary ZIP"):
                    observations.fixtures(report, path)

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
