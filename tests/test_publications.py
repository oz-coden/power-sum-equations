"""Checks for the replay harness, without running the numerical experiments."""

import tempfile
import unittest
from pathlib import Path

from publications import check


class Publications(unittest.TestCase):
    def test_inputs(self):
        data = check.sources()
        self.assertEqual(data["P03"]["points.csv"], (check.ROOT / check.POINTS).read_bytes())

    def test_invalid_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / "SHA256SUMS"
            path.write_text("")
            with self.assertRaisesRegex(ValueError, "missing inputs"):
                check.sources(root)
            path.write_text("0" * 64 + "  ../other.py\n")
            with self.assertRaisesRegex(ValueError, "unexpected"):
                check.sources(root)
            path.write_text("0" * 64 + "  P01/verify.py\n")
            (root / "P01").mkdir()
            (root / "P01/verify.py").write_text("pass")
            with self.assertRaisesRegex(ValueError, "SHA256 mismatch"):
                check.sources(root)

    def test_replay_checks_output(self):
        inputs = {"verify.py": b"print(1)", "expected.txt": b"1\n"}
        check.replay("P01", inputs, False)
        inputs["expected.txt"] = b"2\n"
        with self.assertRaisesRegex(ValueError, "expected.txt"):
            check.replay("P01", inputs, False)
