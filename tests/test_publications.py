"""Checks for the replay harness, without running the numerical experiments."""

import hashlib
import shutil
import tempfile
import unittest
from pathlib import Path

from lab.registry import write
from publications import check


class Publications(unittest.TestCase):
    def test_manifest_uses_local_paths(self):
        manifest = (check.ROOT / "SHA256SUMS").read_text()
        for line in manifest.splitlines():
            digest, name = line.split("  ", 1)
            path = (check.ROOT / name).resolve()
            self.assertTrue(path.is_relative_to(check.ROOT))
            self.assertEqual(digest, hashlib.sha256(path.read_bytes()).hexdigest())

    def test_inputs(self):
        data = check.sources()
        self.assertEqual(set(data), set(check.EXTRA))
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "publications"
            root.mkdir()
            shutil.copy(check.ROOT / "SHA256SUMS", root)
            shutil.copytree(check.ROOT / "P01", root / "P01")
            self.assertEqual(check.sources(root, ["P01"]), {"P01": data["P01"]})
            shutil.copytree(check.ROOT / "P03", root / "P03")
            manifest = root.parent / "moved/study.json"
            write(root.parent / "registry/locations.json", {"r4-004": "moved/study.json"})
            write(manifest, {"id": "r4-004", "resources": {check.POINTS: "renamed.csv"}})
            points = manifest.with_name("renamed.csv")
            points.write_bytes(data["P03"]["points.csv"])
            self.assertEqual(check.sources(root, ["P03"]), {"P03": data["P03"]})
            points.write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "SHA256 mismatch"):
                check.sources(root, ["P03"])
            self.assertEqual(check.sources(root, ["P01"]), {"P01": data["P01"]})

    def test_p18_replay(self):
        # Exercise both shell entry points without running the full prime census.
        inputs = {
            "run.sh": b'echo "${1:-standard}" > mode\n',
            "orbit.sh": b"cp mode orbit\n",
            "candidate_counts.py": b"from pathlib import Path\nPath('orbit').rename('checked')",
            "small.py": b"from pathlib import Path\nprint(Path('checked').read_text().strip())",
            "small.txt": b"standard\n",
        }
        check.replay("P18", inputs, False)
        with self.assertRaisesRegex(ValueError, "small.txt"):
            check.replay("P18", inputs, True)
        inputs["small.txt"] = b"audit\n"
        check.replay("P18", inputs, True)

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
