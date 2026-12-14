import csv
import gzip
import io
import json
import subprocess
import sys
import tempfile
import unittest
import warnings
import zipfile
from pathlib import Path
from unittest.mock import Mock, patch

import yaml

from lab.core import ROOT, SERIES, digest, git
from lab.execution import Budget, execute, tally
from lab.integrity import graph, independence
from lab.lifecycle import package
from lab.registry import Registry, read, write
from lab.strict import canonical_json_bytes, load_json, load_jsonl, parse_csv, read_zip_members


class Boundary(unittest.TestCase):
    def test_ambiguous_json(self):
        for v in [
            rb'{"a":{"a":2,"\u0061":4}}',
            b"NaN",
            b"1e9999",
            b"-Infinity",
            b"\xff",
            rb'"\udfff"',
            b"{}{}",
        ]:
            with self.subTest(v=v), self.assertRaises(ValueError):
                load_json(v)
        with self.assertRaises(ValueError):
            load_jsonl(b"{}\n\n")
        with self.assertRaises(ValueError):
            load_jsonl(b"{}\n{}", max_records=1)
        raw = b"9" * 6000
        self.assertEqual(canonical_json_bytes(load_json(raw)), raw + b"\n")

    def test_replay_csv_is_independent_of_jsonl(self):
        # Rebind the CSV digest after each mutation, leaving valid JSONL untouched.
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)

            def record(work=1, peak="105286"):
                return dict(
                    work=work, peak_python_bytes=peak, result=dict(complete=True, cpu_seconds=1)
                )

            raw = canonical_json_bytes(record())
            spec = dict(
                id="inverse",
                fields=["work", "peak_python_bytes", "result"],
                rows=1,
                path="x.jsonl.gz",
                csv="x.csv.gz",
                sha256=digest(raw),
            )
            (folder / spec["path"]).write_bytes(gzip.compress(raw))

            def encode(work, complete, clock, peak="105286"):
                data = io.StringIO()
                writer = csv.writer(data)
                writer.writerow(spec["fields"])
                writer.writerow(
                    [work, peak, json.dumps(dict(complete=complete, cpu_seconds=clock))]
                )
                payload = data.getvalue().encode()
                table = spec | dict(csv_sha256=digest(payload))
                return {
                    "datasets/fixture/manifest.json": canonical_json_bytes(
                        dict(implementation_sha="input", datasets=[table])
                    ),
                    "datasets/fixture/x.jsonl.gz": gzip.compress(raw),
                    "datasets/fixture/x.csv.gz": gzip.compress(payload),
                }

            before = encode(1, True, 1)
            registry = Mock()
            registry.get.side_effect = lambda sid, k: before[k]

            def replay(*args):
                for key, value in encode(*args).items():
                    (folder / Path(key).name).write_bytes(value)
                from lab.integrity import compare_records

                return compare_records(
                    registry,
                    "fixture",
                    folder,
                    load_json(before["datasets/fixture/manifest.json"]),
                    read(folder / "manifest.json"),
                    "implementation_sha",
                )

            # Both encodings may record a different allocation peak on a new host.
            raw = canonical_json_bytes(record(peak="105774"))
            spec.update(sha256=digest(raw))
            self.assertEqual(replay(1, True, 0.25, "105774"), 1)
            for values in [(2, True, 0), (1, 1, 0), (1, False, 1)]:
                with self.subTest(values=values), self.assertRaises(ValueError):
                    replay(*values)

            raw = canonical_json_bytes(record(work=2))
            spec.update(sha256=digest(raw))
            with self.assertRaises(ValueError):
                replay(1, True, 1)

    def test_csv(self):
        for row in [
            b"a,b\n1",
            b"a,a\n1,2",
            b"a,b\n1,2,3",
            b'a,b\n"1,2',
            b"a,b\n-0,2",
            b"a,b\n01,3",
        ]:
            with self.assertRaises(ValueError):
                parse_csv(row, expected_header=["a", "b"], integer_columns=["a"])

    def test_archive(self):
        b = io.BytesIO()
        with zipfile.ZipFile(b, "w") as z, warnings.catch_warnings():
            warnings.simplefilter("ignore")
            for _ in range(2):
                z.writestr("x", "1")
        with self.assertRaises(ValueError):
            read_zip_members(b.getvalue(), expected_members=["x"])

    def test_zip_boundary(self):
        b = io.BytesIO()
        with zipfile.ZipFile(b, "w") as z:
            z.writestr("x", "1")
            z.comment = b"ok"
        raw = b.getvalue()
        self.assertEqual(read_zip_members(raw, expected_members=["x"]), {"x": b"1"})
        for bad in (raw + b"junk", raw[:-1]):
            with self.assertRaises(ValueError):
                read_zip_members(bad, expected_members=["x"])

    def test_budget(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            for i, (code, b) in enumerate(
                [
                    ("import time;time.sleep(1)", Budget(seconds=0.1)),
                    ('print("a"*9999)', Budget(output=10)),
                    ("import time; time.sleep(.3)", Budget(rss=4)),
                ]
            ):
                with self.assertRaises(ValueError):
                    execute(["python", "-c", code], d, d / str(i), b)
            (d / "data.jsonl").write_text("{}\n{}\n")
            with self.assertRaises(ValueError):
                tally(d, Budget(rows=1))

    def test_indirect(self):
        sources = {"x.py": b"import middle", "middle.py": b"import y", "y.py": b""}
        with self.assertRaises(ValueError):
            graph(sources, {"x.py"}, {"y.py"})
        with self.assertRaises(ValueError):
            graph(sources, {"y.py"}, {"x.py"})
        self.assertGreater(independence(Registry())["modules"], 150)

    def test_reserved_id(self):
        from lab.lifecycle import new

        with self.assertRaisesRegex(ValueError, "reserved"):
            new("all")

    def test_workflow(self):
        ws = list((ROOT / ".github/workflows").glob("*.yml"))
        self.assertEqual(len(ws), 1)
        jobs = yaml.safe_load(ws[0].read_bytes())["jobs"]
        self.assertEqual(set(jobs), {"platform", "regression", "acceptance"})
        self.assertEqual(jobs["acceptance"]["needs"], ["platform", "regression"])
        r = Registry()
        self.assertEqual(sum(len(r.units[s]["browser"]) for s in SERIES), 9)
        self.assertEqual(sum(len(r.units[s]["check"]) for s in SERIES), 70)
        all_studies = sorted(r.index.keys() - {"shared"})
        for f in ["lab/registry.py", "registry/lock.json", "new", "src/powersum/model.py"]:
            self.assertEqual(r.route([f]), all_studies)
        file = str(r.files["datasets/r3-005/manifest.json"].relative_to(r.root))
        self.assertEqual(r.route([file]), ["r3-005"])
        previous = dict(r.pins)
        previous["r3-005"] = dict(previous["r3-005"], files={})
        self.assertEqual(r.route([file, "registry/lock.json"], (previous, r.index)), ["r3-005"])
        self.assertEqual(
            r.route(["registry/lock.json", "unknown"], (previous, r.index)), all_studies
        )
        self.assertEqual(r.route([r.index["r3-004"]]), ["r3-004", "r3-005"])
        batches = r.batches(all_studies)
        self.assertLessEqual(len(batches), 4)
        self.assertEqual(sorted(" ".join(batches).split()), all_studies)


class Location(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.base = Path(cls.tmp.name)
        cls.root = cls.base / "other path"
        git("clone", "--quiet", "--shared", str(ROOT), str(cls.root))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def cli(self, *args):
        return subprocess.check_output(
            [sys.executable, str(self.root / "pslab.py"), *args], cwd=self.base, text=True
        )

    def test_r4_without_shared_objects(self):
        clean = self.base / "isolated clone"
        git("clone", "-q", "--no-local", "--no-checkout", str(ROOT), str(clean))
        git("checkout", "-q", "--detach", git("rev-parse", "HEAD").decode().strip(), root=clean)
        self.assertFalse((clean / ".git/objects/info/alternates").exists())
        from lab.tables import verify_sources

        cloned = Registry(clean)
        old = read(cloned.files["datasets/r3-001/manifest.json"])
        verify_sources(cloned, "r3-001", old, "implementation_sha")
        subprocess.check_call(
            [
                sys.executable,
                str(clean / "pslab.py"),
                "check",
                "r4-001",
                "--out",
                str(self.base / "r4-evidence"),
            ],
            cwd=self.base,
        )
        self.assertEqual(git("status", "--porcelain", root=clean), b"")

    def test_current_cli(self):
        args = "--n 2 --p 2 --q 1 --c 0 --height 5".split()
        self.assertEqual(json.loads(self.cli("math", "count", *args))["ordered"], 13)
        mapped = json.loads(self.cli("math", "map", *args))
        request = self.base / "request.json"
        write(request, mapped["subject"])
        second = self.base / "new.json"
        self.cli("math", "search", request, "--output", second)
        result = read(second)
        self.assertEqual(len(result["solutions"]), 13)
        self.assertEqual(
            result["provenance"]["input_hashes"]["subject"], digest(request.read_bytes())
        )
        request.write_text('{"extra":1,"extra":1}')
        bad = subprocess.run(
            [
                sys.executable,
                str(self.root / "pslab.py"),
                "math",
                "search",
                request,
                "--output",
                second,
            ],
            capture_output=True,
        )
        self.assertNotEqual(bad.returncode, 0)
        self.assertIn(b"duplicate JSON key", bad.stderr)

    def test_lifecycle(self):
        sid = "example-square"
        self.cli("new", sid)
        git("add", ".", root=self.root)
        git(
            "-c",
            "user.name=Fixture",
            "-c",
            "user.email=fixture@localhost",
            "commit",
            "-qm",
            "Fixture",
            root=self.root,
        )
        self.assertEqual(json.loads(self.cli("route", "--base", "HEAD^")), [sid])
        self.cli("candidate", sid, "--out", "candidate")
        self.assertEqual(read(self.base / "candidate/candidate.json")["status"], "CANDIDATE")
        self.assertEqual(
            json.loads((self.base / "candidate/experiment/product/values.json").read_bytes()),
            [4, 9, 25],
        )
        moved = (self.base / "candidate").rename(self.base / "download")
        verify = [sys.executable, "-m", "lab.measure", str(moved), "--formal", sid, "--out"]
        subprocess.run([*verify, str(self.base / "summary.json")], cwd=self.root, check=True)
        (moved / "experiment/product/values.json").unlink()
        bad = subprocess.run(
            [*verify, str(self.base / "bad.json")], cwd=self.root, capture_output=True
        )
        self.assertIn(b"incomplete evidence", bad.stderr)
        self.assertNotEqual(bad.returncode, 0)
        self.cli("stage", sid, "--out", "kit")
        (self.base / "kit/generated").mkdir()
        (self.base / "kit/generated/values.json").write_text("[4,9,true]")
        with self.assertRaises(subprocess.CalledProcessError):
            subprocess.run(
                [sys.executable, f"kits/{sid}/oracle.py"],
                cwd=self.base / "kit",
                capture_output=True,
                check=True,
            )

    def test_move(self):
        r = Registry(self.root)
        key = "datasets/r3-005/manifest.json"
        sid = "r3-005"
        old = r.get(sid, key)
        manifest = self.root / r.index[sid]
        current = manifest.parent
        newpath = self.root / "moved"
        current.rename(newpath)
        index = read(self.root / "registry/locations.json")
        index[sid] = "moved/study.json"
        write(self.root / "registry/locations.json", index)
        reg = Registry(self.root)
        self.assertEqual(r.pins, reg.pins)
        self.assertEqual(reg.get(sid, key), old)
        self.assertIn("PASS", self.cli("check", "phase-0", "--out", "early"))
        self.cli("stage", sid, "--out", "relocated")
        for args in [
            ["-m", "verification.check_r3_005_evidence"],
            ["-m", "verification.r3_005_research"],
            ["experiments/r3_005.py", "--worker", "produce", "--output", "fresh"],
        ]:
            subprocess.run(
                [sys.executable, *args],
                cwd=self.base / "relocated",
                check=True,
                capture_output=True,
            )
        self.assertEqual(read(self.base / "relocated/fresh/manifest.json")["primary_rows"], 9846)
        self.assertEqual(
            json.loads(
                self.cli(
                    "math", "count", "--n", "2", "--p", "2", "--q", "1", "--c", "0", "--height", "5"
                )
            )["ordered"],
            13,
        )
        with self.assertRaises(ValueError):
            reg.resolve(sid, key, dict(version="2.0.0", sha256="0" * 64))
        with self.assertRaises(ValueError):
            reg.get("phase-1", key)
        bound = reg.files[key]
        link = self.base / "same-content"
        bound.rename(link)
        bound.symlink_to(link)
        with self.assertRaises(ValueError):
            reg.get(sid, key)
        bound.unlink()
        link.rename(bound)
        once = Path.read_bytes

        def swap(p):
            raw = once(p)
            if p == bound:
                p.write_bytes(b"{}")
            return raw

        with patch.object(Path, "read_bytes", swap):
            self.assertEqual(reg.get(sid, key), old)
        with self.assertRaises(ValueError):
            reg.get(sid, key)
        bound.write_bytes(old)
        spec = read(newpath / "study.json")
        spec["resources"]["alias"] = spec["resources"][key]
        write(newpath / "study.json", spec)
        with self.assertRaises(ValueError):
            Registry(self.root)
        write(newpath / "study.json", r.units[sid])
        newpath.rename(current)
        write(self.root / "registry/locations.json", r.index)

    def test_packages(self):
        # Review the reader-facing texts explicitly, including the bilingual note
        # and the correction accompanying the original covering argument.
        common = {"literature.md", "mathematics.md"}
        texts = {
            "phase-5": {
                "README.md",
                "note.en.md",
                "note.ja.md",
                "claims-and-evidence.md",
                "prior-art-search.md",
            },
            "r3-003": common | {"counterexample.md"},
            "r3-004": common | {"README.md"},
            "r3-005": common | {"correction-L01.md"},
            "r3-006": common | {"README.md", "results.md"},
        }
        r = Registry(self.root)
        for sid, expected in texts.items():
            d = self.base / sid
            package(r, sid, d.with_suffix(".zip"))
            with zipfile.ZipFile(d.with_suffix(".zip")) as z:
                z.extractall(d)
                names = z.namelist()
                self.assertIn("docs/licensing.md", names)
                self.assertEqual(len(names), len(set(names)))
                self.assertCountEqual(
                    [Path(n).name for n in names if n.endswith(".md")],
                    expected | {"RUN.md", "LICENSE.md", "CC-BY-4.0.md", "licensing.md"},
                )
                self.assertEqual(
                    set(names), set(read(d / "provenance.json")["files"]) | {"provenance.json"}
                )
            for name, sha in read(d / "provenance.json")["files"].items():
                self.assertEqual(digest((d / name).read_bytes()), sha)
            for name in r.units[sid]["package"]:
                if name.endswith(".py"):
                    p = d / name
                    subprocess.run(
                        [sys.executable, p.name], cwd=p.parent, check=True, capture_output=True
                    )
