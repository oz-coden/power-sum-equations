"""Cross-record and physical constraints independent of receipt digests."""

import gzip
import unittest
import zipfile

from lab import observations, transfers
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
