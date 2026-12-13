"""Replay the V1 CI entry points only inside the archived tree."""

import tempfile
from pathlib import Path

from .archive import BASE, ROOT, checkout, git, require
from .registry import read, write
from .runner import Budget, artifacts, execute


def replay(out, cff, browser, group):
    out.mkdir(parents=True, exist_ok=False)
    contract = read(ROOT / "archive/workflows.json")
    receipt = dict(commit=BASE, group=group, steps=[], status="INCOMPLETE")
    try:
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp) / "v1"
            checkout(work)
            for name, entry in contract.items():
                if group != "all" and group != name:
                    continue
                for i, args in enumerate(entry["commands"]):
                    cmd = [
                        s.replace("$RUNNER_TEMP/cff-schema.json", str(cff))
                        .replace(
                            "$RUNNER_TEMP/chrome-headless-shell-linux64/chrome-headless-shell",
                            str(browser),
                        )
                        .replace("$RUNNER_TEMP", str(out))
                        for s in args
                    ]
                    info = execute(
                        cmd,
                        work,
                        out / f"{name}-{i}.log",
                        Budget(cpu=600, seconds=720, output=256 * 1024**2),
                    )
                    receipt["steps"].append(info)
            require(
                receipt["steps"]
                and not git("status", "--porcelain", "--untracked-files=no", root=work),
                "historical worktree",
            )
        receipt["status"] = "PASS"
    finally:
        receipt["artifacts"] = artifacts(out)
        write(out / "receipt.json", receipt)
