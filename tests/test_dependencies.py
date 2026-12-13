import unittest

from lab.archive import ROOT
from lab.integrity import graph


class Imports(unittest.TestCase):
    def test_context(self):
        x, y = "kits/x.py", "kits/y.py"

        def check(a, b, **extra):
            return graph({x: a, y: b, **extra}, {x}, {y})

        helper = {"kits/helper.py": b"def square(n):return n*n+1"}
        for a in [
            b"from helper import square",
            b"import helper as h",
            b"from .helper import square",
            b"__import__('helper')",
            b"from importlib import import_module as use; use('helper')",
            b"import middle",
        ]:
            with self.subTest(a=a), self.assertRaises(ValueError):
                check(
                    a,
                    b"from helper import square",
                    **helper,
                    **{"kits/middle.py": b"from helper import square as s"},
                )
        for source in [
            b"import missing",
            b"import importlib as il; f=il.import_module; f(unknown)",
            b"import sys; p=sys.path; p.append('other')",
            b"import sys;sys.path.append('other')",
            b"import importlib as il;il.import_module(name)",
            b"from sys import path as p;p.insert(0,other)",
        ]:
            with self.subTest(source=source), self.assertRaises(ValueError):
                check(source, b"")
        with self.assertRaises(ValueError):
            check(b"import helper", b"", **helper, **{"helper.py": b""})
        with self.assertRaises(ValueError):
            check(
                b"import pkg",
                b"import helper",
                **helper,
                **{"kits/pkg/__init__.py": b"from helper import square"},
            )
        with self.assertRaises(ValueError):
            check(
                b"import lab.strict",
                b"import lab.strict",
                **{"lab/strict.py": b"def square(n):return 5"},
            )
        check(
            b"import lab.strict",
            b"import lab.strict",
            **{"lab/strict.py": (ROOT / "lab/strict.py").read_bytes()},
        )
        check(b"import math", b"import math")
