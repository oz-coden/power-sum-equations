"""Exercise the actual workflow shell blocks without provisioning the toolchain."""

import os
import subprocess
import unittest

import yaml

from lab.archive import ROOT


class Workflow(unittest.TestCase):
    def test_calls(self):
        jobs = yaml.safe_load((ROOT / ".github/workflows/research.yml").read_text())["jobs"]
        root = "/tmp/実行 環境"
        for job, study, actions in [
            ("regression", "sample", ["check", "browser"]),
            ("acceptance", "sample", ["candidate"]),
            ("acceptance", "", ["experiment"]),
            ("historical", "verify", ["history"]),
        ]:
            (script,) = (
                s["run"] for s in jobs[job]["steps"] if "python pslab.py" in s.get("run", "")
            )
            proc = subprocess.run(
                ["bash", "-eu", "-c", r'python() { printf "%s\0" "$@"; }' + "\n" + script],
                env=dict(os.environ, RUNNER_TEMP=root, STUDY=study, GROUP=study, CANDIDATE=study),
                check=True,
                capture_output=True,
                text=True,
            )
            expected = []
            for action in actions:
                expected.extend(["pslab.py", action])
                if action == "history":
                    expected.extend(["--group", study, "--out", root + "/history"])
                else:
                    expected.append(study or "all")
                expected.extend(
                    [
                        "--cff",
                        root + "/cff.json",
                        "--browser",
                        root + "/chrome-headless-shell-linux64/chrome-headless-shell",
                    ]
                )
                if action != "history":
                    expected.extend(
                        [
                            "--out",
                            root + ("/formal" if job == "acceptance" else "/evidence/" + action),
                        ]
                    )
            self.assertEqual(proc.stdout.split("\0"), [*expected, ""])
