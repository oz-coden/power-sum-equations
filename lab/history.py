"""Replay the V1 CI entry points only inside the archived tree."""

import tempfile
from dataclasses import asdict
from pathlib import Path
from uuid import uuid4

from .archive import BASE, checkout, git, require
from .contract import historical_steps, params_for
from .evidence import added, validate_run
from .registry import sha
from .runner import Budget, execute, files, record_step, seal, tally

LIMIT = Budget(cpu=600, seconds=720, output=256 * 1024**2)


def replay(out, cff, browser, group):
    out.mkdir(parents=True, exist_ok=False)

    receipt = dict(
        schema="historical-4",
        run_id=uuid4().hex,
        params=params_for(out, cff, browser),
        budget=asdict(LIMIT),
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
            defs = historical_steps(group, receipt["params"])
            for d in defs:
                previous = files(out)
                info = execute(d.command, work, out / d.log, LIMIT)
                info.update(
                    run_id=receipt["run_id"],
                    role=d.role,
                    log=d.log,
                    received=sha({}),
                    emitted={},
                    evidence=added(out, previous, d),
                )
                record_step(out, receipt, info)
                tally(out, LIMIT)
            validate_run(out, receipt, defs, "historical", group, LIMIT)
            require(
                receipt["steps"]
                and not git("status", "--porcelain", "--untracked-files=no", root=work),
                "historical worktree",
            )
        receipt.update(tally(out, LIMIT), status="PASS")
    except Exception as error:
        receipt["failure"] = str(error)[:2000]
        raise
    finally:
        seal(out, receipt)
