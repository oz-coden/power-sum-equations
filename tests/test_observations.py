import copy
import io
import tempfile
import unittest
import zipfile
from pathlib import Path

from lab.core import digest
from lab.observations import compare_results, fixtures


class Observations(unittest.TestCase):
    def test_run_results(self):
        original = dict(
            environment={"python": "3.12.16"},
            wall_seconds=1,
            seconds_limit=60,
            limits={"seconds": 60},
            steps=[dict(status="PASS", rows=12, max_rss_kib=100, cpu_seconds=0.2)],
            complete=True,
            decision="execute",
            input_hash="abc",
        )
        other = dict(
            original,
            environment={"python": "3.12.17", "cpu": "other"},
            wall_seconds=2,
            steps=[dict(original["steps"][0], max_rss_kib=125, cpu_seconds=3)],
        )
        compare_results(original, other, "replay")
        for change in (
            dict(complete=False),
            dict(seconds_limit=61),
            dict(limits={"seconds": 61}),
            dict(decision="stop"),
            dict(input_hash="def"),
            dict(steps=[dict(other["steps"][0], rows=11)]),
        ):
            with self.subTest(change=change), self.assertRaises(ValueError):
                compare_results(original, other | change, "replay")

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
