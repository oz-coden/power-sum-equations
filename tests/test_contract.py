"""Regression boundaries for the executable study contract."""

import tempfile
import unittest
from pathlib import Path

from lab.calibration import gate
from lab.contract import check_plan, resolve
from lab.core import ROOT, digest
from lab.evidence import auxiliary, structured_log
from lab.execution import execute
from lab.integrity import graph


class Formal(unittest.TestCase):
    def test_loader_closure(self):
        x, y = "kits/start.py", "kits/ref.py"
        for src in [
            "import sys;sys.path=[]",
            "from sys import path as roots;roots[:0]=['lib']",
            "import sys as s;s.path[0]='lib'",
            "import sys as s;t=s.path;t[:]=[]",
            "import importlib as i;i.import_module('helper')",
            "__import__('a')",
            "from . import forwarded",
            "from helper import square",
            "import tweak",
            *[
                f"import sys as s;s.path.{name}"
                for name in ("insert(0,'lib')", "extend([])", "append('.')")
            ],
        ]:
            with self.subTest(src=src), self.assertRaises(ValueError):
                graph(
                    {
                        x: src.encode(),
                        y: b"from .helper import square",
                        "kits/helper.py": b"def square(n):return n*n+1",
                        "kits/tweak.py": b"from sys import path as p;p[1:]=[]",
                        "kits/forwarded.py": b"from .helper import square as s",
                    },
                    {x},
                    {y},
                    formal=True,
                )
        for extra in [
            {"kits/__init__.py": b"import math"},
            {"helper.py": b"", "kits/helper.py": b""},
        ]:
            with self.assertRaises(ValueError):
                graph(
                    {x: b"import helper" if "helper.py" in extra else b"", y: b"", **extra},
                    {x},
                    {y},
                    formal=True,
                )
        common = "lab/strict.py"
        src = {
            x: b"import lab.strict",
            y: b"import lab.strict",
            common: (ROOT / common).read_bytes(),
        }
        self.assertIn(common, graph(src, {x}, {y}, formal=True)["producer"])
        with self.assertRaises(ValueError):
            graph({**src, common: b"def product(a,b):return a*b"}, {x}, {y}, formal=True)

    def test_runtime_closure(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            (d / "local.py").write_text("n=3")
            for i, code in enumerate(
                ("import local", "import sys; a=sys; a.path[:0]=['.']", "import local")
            ):
                (d / "entry.py").write_text(code)
                allowed = {"entry.py": digest(code.encode())}
                if i == 2:
                    allowed["local.py"] = "0" * 64
                with self.assertRaisesRegex(
                    ValueError, "outside arithmetic role|search path changed"
                ):
                    execute(["python", "entry.py"], d, d / str(i), permitted=allowed)
            allowed = {f.name: digest(f.read_bytes()) for f in d.glob("*.py")}
            for i, args in enumerate((["entry.py"], ["-m", "entry"])):
                execute(["python", *args], d, d / f"ok{i}", permitted=allowed)

    def test_expansion(self):
        args = {"out": "/tmp/結果 A", "cff": "/x/b", "browser": "/tmp/甲"}
        self.assertEqual(
            resolve(["test", "{out}/r", "--cff={cff}", "{browser}"], args),
            ["test", "/tmp/結果 A/r", "--cff=/x/b", "/tmp/甲"],
        )
        for word in ("{oops}", "{out.__class__}", "{out[0]}", "{out!r}", "{", "", None, "x\x00y"):
            with self.assertRaises(ValueError):
                resolve(["a", word], args)
        with self.assertRaises(ValueError):
            resolve(["{out}"], dict(args, out="."))

    def test_ownership(self):
        for name in (
            "01.log",
            "111.log.json",
            "binding.json",
            "receipt.json",
            "candidate.json",
            "product/x",
            "taken",
            "taken/x",
        ):
            with self.assertRaises(ValueError):
                check_plan(
                    dict(
                        results=dict(method="snapshot", check=["taken"], browser=[name]),
                        experiment=[["a"]],
                        check=[["c"]],
                        browser=[["b"]],
                    )
                )
        with self.assertRaises(ValueError):
            check_plan(
                dict(
                    results=dict(method="snapshot", check=[], browser=["a.json"]),
                    experiment=[["a"]],
                    check=[],
                    browser=[],
                )
            )

    def test_report_shape(self):
        with tempfile.TemporaryDirectory() as td:
            f = Path(td) / "report.json"
            for text in ("", "[]", "{}", '{"ok":1}', '{"status":"INCOMPLETE"}', '{"x":1}'):
                f.write_text(text)
                with self.assertRaises(ValueError):
                    auxiliary(f, False)
            f.write_text('{"ok":true}')
            auxiliary(f, False)
            with self.assertRaises(ValueError):
                f.write_text('{"status":"FAIL"}')
                structured_log(f, {}, False)
            f = f.with_suffix(".jsonl")
            f.write_bytes(b"")
            auxiliary(f, False)

    def test_calibration_edges(self):
        for sid, time, project in [
            ("r3-002", 5, 55),
            ("r3-003", 3, None),
            ("r3-004", 5, 50),
            ("r3-005", 5, 50),
        ]:
            gate(sid, time - 0.001, project and project - 0.001, 59.999)
            if sid != "r3-005":
                gate(sid, time, project, 59)
            for bad in [(time + 0.1, 1, 59), (1, 1, 60.1), (True, 1, 59), (1, 1, float("nan"))]:
                with self.assertRaises(ValueError):
                    gate(sid, *bad)
            if project:
                with self.assertRaises(ValueError):
                    gate(sid, 1, project + 0.1, 59)
        for pair in ((5, 49), (4, 50)):
            with self.assertRaises(ValueError):
                gate("r3-005", *pair, 59)
