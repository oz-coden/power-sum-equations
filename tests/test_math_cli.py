"""Round-trip the staged CLI and check its files independently of the solver."""

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from foundation.oracle import certificate_checker, local_v2_checker
from lab.__main__ import stage_math
from lab.core import git
from lab.registry import Registry
from src.powersum import Equation, Subject, local_v2, modular
from src.powersum.maps import query


class Commands(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.project = Path(tmp.name) / "projection"
        Registry().stage(cls.project, ["phase-3"])

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.input = self.folder / "input.json"
        self.output = self.folder / "result.json"
        self.state = self.folder / "state.json"
        self.subject = Subject(Equation(2, 1, 1), 2)
        self.input.write_text(json.dumps(self.subject.to_dict()))

    def invoke(self, *args, error=None, revision="1" * 40):
        module = "operations"
        if args[0] in ("map", "search"):
            module += "." + args[0] + "_cli"
            args = args[1:]
        proc = subprocess.run(
            [sys.executable, "-P", "-m", module, *args],
            cwd=self.folder,
            env=dict(os.environ, PYTHONPATH=str(self.project), PSLAB_SOURCE_REVISION=revision),
            capture_output=True,
            text=True,
        )
        if error:
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn(error, proc.stderr)
        else:
            self.assertEqual(proc.returncode, 0, proc.stderr)
            return json.loads(proc.stdout)

    def test_lean_projection(self):
        for module, limit in [
            ("operations", 9),
            ("operations.map_cli", 7),
            ("operations.search_cli", 12),
        ]:
            path = self.folder / module
            stage_math(path, module)
            files = {
                str(f.relative_to(path))
                for f in path.rglob("*")
                if f.is_file() and ".git" not in f.parts
            }
            self.assertLessEqual(len(files), limit)
            self.assertEqual(
                "datasets/known-solutions.csv" in files, module == "operations.map_cli"
            )
            self.project = path
            if module == "operations.map_cli":
                result = self.invoke(
                    "map", "--n", "6", "--p", "6", "--q", "1", "--c", "0", "--domain", "positive"
                )
                self.assertEqual(result["existence"], "yes")
            elif module == "operations.search_cli":
                self.invoke("search", self.input, "--output", self.output)
                hashes = json.loads(self.output.read_text())["provenance"]["input_hashes"]
                self.assertEqual(set(hashes), files | {"subject"})
            else:
                self.invoke("sixth-certificate", self.output)

    def test_output_aliases_preserve_inputs(self):
        original = self.input.read_bytes()
        hard = self.folder / "hard"
        hard.hardlink_to(self.input)
        link = self.folder / "symlink"
        link.symlink_to(self.input)
        for alias in (self.input, "input.json", hard, link):
            with self.subTest(alias=alias):
                self.invoke("search", self.input, "--output", alias, error="distinct")
                self.invoke("certificate", self.input, alias, error="distinct")
                self.assertEqual(self.input.read_bytes(), original)
                self.assertTrue(self.input.samefile(self.folder / alias))
        self.invoke(
            "search", self.input, "--output", self.output, "--checkpoint", hard, error="distinct"
        )
        self.invoke(
            "search",
            self.input,
            "--output",
            self.state,
            "--checkpoint",
            "state.json",
            error="distinct",
        )
        self.assertFalse(self.state.exists())
        self.assertFalse(self.output.exists())

    def test_certificate_dispatch(self):
        for invalid in (None, [], 1, "sixth-certificate", False):
            self.input.write_text(json.dumps(invalid))
            self.invoke("certificate", self.input, self.output, error="JSON object")
            self.assertFalse(self.output.exists())
        v1 = modular.request_for(self.subject.equation, 7)
        v2 = local_v2.request_for(self.subject, 7)
        for request, checker in [(v1, certificate_checker), (v2, local_v2_checker)]:
            self.input.write_text(json.dumps(request))
            self.invoke("certificate", self.input, self.output)
            checker.check(json.loads(self.output.read_text()), request)
        self.invoke("sixth-certificate", self.output)
        cert = json.loads(self.output.read_text())
        self.assertEqual(cert["kind"], "sixth-unit-structure")
        certificate_checker.check(cert, cert["request"])

    def test_map_and_source_share_curated_witnesses(self):
        for p, expected in [(5, "unknown"), (6, "yes")]:
            via_cli = self.invoke(
                "map", "--n", "6", "--p", str(p), "--q", "1", "--c", "0", "--domain", "positive"
            )
            self.assertEqual(via_cli["existence"], expected)
            self.assertEqual(via_cli, query(Subject(Equation(6, p, 1, 0, "positive"))))

    def test_reject_mixed_shard_metadata(self):
        args = ("search", self.input, "--output", self.output, "--checkpoint", self.state)
        self.invoke(*args)
        original = self.state.read_bytes()
        for key, value in [("algorithm", "mitm_sort"), ("moduli", [3]), ("mode", "count")]:
            state = json.loads(original)
            state["completed"][0][key] = value
            payload = json.dumps(state["completed"], sort_keys=True, separators=(",", ":")).encode()
            state["payload_hash"] = hashlib.sha256(payload).hexdigest()
            self.state.write_text(json.dumps(state))
            self.invoke(*args, error="shard")

    def test_document_only_resume_and_changed_code(self):
        args = ("search", self.input, "--output", self.output, "--checkpoint", self.state)
        self.invoke(*args)
        old = json.loads(self.state.read_text())
        (self.project / "README.md").write_text("# Updated documentation\n")
        git(
            "-c",
            "user.name=Test",
            "-c",
            "user.email=test@localhost",
            "commit",
            "-qm",
            "Docs",
            "README.md",
            root=self.project,
        )
        self.invoke(*args, revision="2" * 40)
        new = json.loads(self.state.read_text())
        self.assertEqual(new["binding"], old["binding"])
        self.assertEqual(new["completed"], old["completed"])
        self.assertEqual(new["origin"], old["provenance"])
        for field in ("source_revision", "projection_sha"):
            self.assertNotEqual(new["origin"][field], new["provenance"][field])
        body = self.state.read_bytes()
        checker = self.project / "verification/subject_contract.py"
        source = checker.read_bytes()
        try:
            checker.write_bytes(source + b"\n# new version\n")
            self.invoke(*args, error="Checkpoint version")
        finally:
            checker.write_bytes(source)
        self.input.write_text(self.input.read_text() + "\n")
        self.invoke(*args, error="Checkpoint version")
        self.assertEqual(self.state.read_bytes(), body)
