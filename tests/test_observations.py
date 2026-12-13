import copy
import io
import tempfile
import unittest
import zipfile
from pathlib import Path

from lab.core import ROOT, digest
from lab.observations import fixtures, runtime, signature
from lab.registry import read


class Observations(unittest.TestCase):
    def test_fixed_subjects(self):
        profiles = read(ROOT / "registry/observations.json")
        from lab.core import SERIES
        from lab.registry import Registry

        r = Registry()
        expected = {
            f"{group}/{sid}/{i}"
            for sid in SERIES
            for group in ("experiment", "check", "browser")
            for i in range(len(r.units[sid][group]))
        }
        self.assertEqual(set(profiles), expected)
        self.assertEqual(
            {k for k, v in profiles.items() if "signature" not in v},
            {f"experiment/r3-00{i}/0" for i in range(1, 6)},
        )
        sample = dict(
            checked_sha="a" * 40,
            selected_input_sha256={"file": "0" * 64},
            failures=[],
            wall_seconds=1,
        )
        expected = signature(sample, {})
        self.assertEqual(signature(dict(sample, wall_seconds=0.01), {}), expected)
        for update in [
            dict(checked_sha="b" * 40),
            dict(selected_input_sha256={}),
            dict(failures=["bad"]),
        ]:
            self.assertNotEqual(signature(dict(sample, **update), {}), expected)

    def test_environment(self):
        for key in ("python", "platform"):
            for bad in ["", " ", False, [], {}, 1, "value\n"]:
                with self.assertRaises(ValueError):
                    runtime(key, bad)
        runtime("python", "3.12.10")

    def test_cases(self):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as z:
            z.writestr("input", b"test")
        data = buf.getvalue()
        cases = [
            dict(
                case=str(i),
                group="audit40" if i < 40 else "new",
                expected="zip",
                rejected_at="zip",
                artifact=dict(bytes=len(data), sha256=digest(data)),
            )
            for i in range(132)
        ]
        doc = dict(cases=cases, counts=dict(audit40=40, new=92), layers=dict(zip=132))
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "rebound.zip"
            with zipfile.ZipFile(path, "w") as z:
                for c in cases:
                    z.writestr(c["case"] + ".zip", data)
            fixtures(doc, path)
            for update in [
                dict(case="0"),
                dict(case="other"),
                dict(expected="json"),
                dict(artifact=dict(bytes=len(data), sha256="0" * 64)),
            ]:
                bad = copy.deepcopy(doc)
                bad["cases"][-1].update(update)
                with self.assertRaises(ValueError):
                    fixtures(bad, path)
            for missing in (0, 131):
                with self.assertRaises(ValueError):
                    fixtures(
                        dict(doc, cases=cases[:missing], counts=dict(audit40=0, new=missing)), path
                    )
