"""Replay the V1 CI entry points only inside the archived tree."""

import tempfile
from pathlib import Path
from uuid import uuid4

from .archive import BASE, ROOT, checkout, git, require
from .registry import read
from .runner import Budget, execute, record_step, seal


def replay(out, cff, browser, group):
    out.mkdir(parents=True, exist_ok=False)
    contract = read(ROOT / "archive/workflows.json")
    receipt = dict(
        schema="historical-3",
        run_id=uuid4().hex,
        params=dict(out=str(out), cff=str(cff), browser=str(browser)),
        revision=git("rev-parse", "HEAD").decode().strip(),
        commit=BASE,
        group=group,
        steps=[],
        status="INCOMPLETE",
    )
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
                    info.update(run_id=receipt["run_id"], log=f"{name}-{i}.log")
                    record_step(out, receipt, info)
            require(
                receipt["steps"]
                and not git("status", "--porcelain", "--untracked-files=no", root=work),
                "historical worktree",
            )
        receipt["status"] = "PASS"
    finally:
        seal(out, receipt)
