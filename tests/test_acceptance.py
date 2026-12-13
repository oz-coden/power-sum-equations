"""Mutation tests for V2 acceptance. Nothing in the source checkout is edited."""

import gzip
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from lab.archive import ROOT, digest, git
from lab.integrity import replay_rows
from lab.lifecycle import candidate, new
from lab.measure import collect
from lab.registry import Registry, read, write
from lab.runner import execute, run, seal


class Studies(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.repo = self.base / "repo"
        git("clone", "-q", "--shared", str(ROOT), str(self.repo))
        new("square", self.repo)
        self.study = self.repo / "studies/square"
        self.producer = self.study / "produce.py"
        self.code = self.producer.read_text()

    def commit(self):
        r = Registry(self.repo, refresh=True)
        git("add", ".", root=self.repo)
        git(
            "-c",
            "user.name=Test",
            "-c",
            "user.email=test@localhost",
            "commit",
            "-qm",
            "Fixture",
            root=self.repo,
        )
        return r

    def test_required_product(self):
        for i, body in enumerate(
            [
                "pass",
                "out.mkdir()",
                "out.mkdir(); (out/'values.json').touch()",
                self.code + "\n(out/'extra').touch()",
                *[
                    self.code + f"\n(out/'values.json').write_text({v!r})"
                    for v in ("[999]", "[4,9]", "[4,9,25.0]", "[true,9,25]", "[0,1,10,28]")
                ],
            ]
        ):
            with self.subTest(i=i), self.assertRaises((ValueError, OSError)):
                self.producer.write_text("from pathlib import Path\nout=Path('generated')\n" + body)
                run(Registry(self.repo, refresh=True), "square", "experiment", self.base / str(i))

    def test_wrong_candidate_and_oracle(self):
        self.producer.write_text(self.code.replace("x**2", "x**2+1"))
        out = self.base / "invalid"
        with self.assertRaisesRegex(ValueError, "recomputation"):
            candidate(self.commit(), "square", out, None, None)
        self.assertFalse((out / "candidate.json").exists())
        self.producer.write_text(self.code)
        oracle = self.study / "oracle.py"
        code = oracle.read_text()
        for i, src in enumerate(
            ["print(42)", code.replace("hashlib.sha256(raw)", "hashlib.sha256(b'other')")]
        ):
            oracle.write_text(src)
            with self.assertRaises(ValueError):
                run(Registry(self.repo, refresh=True), "square", "experiment", self.base / str(i))

    def test_preserve_empty_set_and_reject_late_change(self):
        write(self.study / "plan.json", {"scope": "fixture", "values": []})
        reg = self.commit()
        out = self.base / "candidate"

        def swap(*args, **kwargs):
            result = run(*args, **kwargs)
            if args[2] == "check":
                (out / "experiment/product/values.json").write_text("[1]")
            return result

        with patch("lab.lifecycle.run", side_effect=swap), self.assertRaises(ValueError):
            candidate(reg, "square", out, None, None)
        self.assertFalse((out / "candidate.json").exists())
        candidate(reg, "square", self.base / "ok", None, None)

    def test_fixed_input(self):
        u = read(self.study / "study.json")
        for name in ("helper.py", "manifest.json"):
            (self.study / name).write_text("{}")
            u["resources"]["kits/square/" + name] = name
        write(self.study / "study.json", u)
        for i, name in enumerate(["oracle.py", "helper.py", "plan.json", "manifest.json", "extra"]):
            self.producer.write_text(
                self.code + f"\nPath('kits/square/{name}').write_text('print(42)')"
            )
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "fixed input"):
                run(Registry(self.repo, refresh=True), "square", "experiment", self.base / str(i))

    def test_recomputed_step(self):
        from lab.runner import Budget, sidecar, tally

        r = self.commit()
        out = self.base / "result"
        run(r, "square", "experiment", out)
        seen = set()
        collect(out, r, "experiment", "square", seen)
        with self.assertRaisesRegex(ValueError, "duplicate"):
            collect(out, r, "experiment", "square", seen)
        for key, value in [
            ("role", "oracle"),
            ("exit_code", 2),
            ("seconds", 361),
            ("cpu", 301),
            ("rss_bytes", 4 * 1024**3),
            ("emitted", {}),
            ("received", "0" * 64),
        ]:
            folder = self.base / key
            shutil.copytree(out, folder)
            z = read(folder / "receipt.json")
            for f in ("receipt.json", "binding.json"):
                (folder / f).unlink()
            del z["artifacts"]
            step = z["steps"][0]
            step[key] = value
            write(folder / "00.log.json", sidecar(z, step))
            z.update(tally(folder, Budget()))
            seal(folder, z)
            with self.subTest(key=key), self.assertRaises(ValueError):
                collect(folder, r, "experiment", "square")

    def test_verifier_arguments_and_browser(self):
        u = read(self.study / "study.json")
        oracle = self.study / "oracle.py"
        oracle.write_text(
            "import sys,pathlib\nassert pathlib.Path(sys.argv.pop(1)).is_absolute()\n"
            + oracle.read_text()
        )
        for cmd in (u["check"][1], u["results"]["verify"]):
            cmd.append("{out}")
        u["resources"]["kits/square/observe.py"] = "observe.py"
        u["browser"] = [["python", "kits/square/observe.py", "{out}"]]
        u["results"]["browser"] = ["observation.json"]
        write(self.study / "study.json", u)
        observed = self.study / "observe.py"
        for i, raw in enumerate(["", '{"ok":true}']):
            observed.write_text(
                f'from pathlib import Path\nimport sys\n(Path(sys.argv[1])/"observation.json").write_text({raw!r})'
            )
            r = self.commit()
            out = self.base / f"候補 {i}"
            if i:
                run(r, "square", "check", self.base / "単独 検査")
                candidate(r, "square", out, None, None)
                c = read(out / "candidate.json")
                self.assertEqual(c["files"]["browser/observation.json"], digest(raw.encode()))
            else:
                with self.assertRaises(ValueError):
                    candidate(r, "square", out, None, None)
                self.assertFalse((out / "candidate.json").exists())

    def test_rebound_receipt(self):
        r = self.commit()
        original = self.base / "original"
        run(r, "square", "experiment", original)
        collect(original, r, "experiment", "square")
        for case in [
            "log",
            "removed",
            "revision",
            "projection",
            "foreign",
            "name",
            "steps",
            "forged",
        ]:
            q = self.base / case
            shutil.copytree(original, q)
            z = read(q / "receipt.json")
            step = z["steps"][0]
            if case == "log":
                step["log_sha256"] = z["artifacts"]["product/values.json"]
            if case == "removed":
                (q / "product/values.json").unlink()
            if case in ("revision", "projection"):
                z[case] = "0" * 40
            if case == "foreign":
                step["run_id"] = "1" * 32
            if case == "name":
                step["log"] = "expected.log"
            if case == "steps":
                z["steps"] = []
            if case == "forged":
                raw = b"[1,2,3]"
                (q / "product/values.json").write_bytes(raw)
                z["validation"]["files"]["values.json"] = digest(raw)
            del z["artifacts"]
            (q / "binding.json").unlink()
            (q / "receipt.json").unlink()
            seal(q, z)
            with self.subTest(case=case), self.assertRaises(ValueError):
                collect(q, r, "experiment", "square")


class Tables(unittest.TestCase):
    def test_scope_and_rebinding(self):
        sid = "r3-005"
        r = Registry()
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "workspace"
            proj = r.stage(dest, [sid])
            execute(
                ["python", "experiments/r3_005.py", "--worker", "produce", "--output", "generated"],
                dest,
                Path(tmp) / "worker.log",
            )
            folder = dest / "generated"
            path = folder / "manifest.json"
            m = read(path)
            self.assertEqual(replay_rows(r, sid, folder, proj), 9846)
            for k, v in dict(
                coverage="global",
                complete=False,
                plan_sha256="0" * 64,
                extra=True,
                primary_rows=True,
                schema_version="other",
            ).items():
                write(path, m | {k: v})
                with self.subTest(k=k), self.assertRaises(ValueError):
                    replay_rows(r, sid, folder, proj)
            for t in m["datasets"]:
                for field, h in [("path", "sha256"), ("csv", "csv_sha256")]:
                    file = folder / t[field]
                    data = gzip.decompress(file.read_bytes()).replace(
                        m["input_hash"].encode(), b"0" * 64
                    )
                    t[h] = digest(data)
                    file.write_bytes(gzip.compress(data))
            write(path, m | {"input_hash": "0" * 64})
            with self.assertRaises(ValueError):
                replay_rows(r, sid, folder, proj)

    def test_phase_two_history(self):
        r = Registry()
        with tempfile.TemporaryDirectory() as tmp:
            for i in range(2):
                out = Path(tmp) / str(i)
                run(r, "phase-2", "experiment", out)
                self.assertEqual(
                    (out / "product/map.json").read_bytes(),
                    r.get("phase-2", "datasets/phase-2/map.json"),
                )
