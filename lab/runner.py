"""Linux process supervision for trusted research programs, not a security sandbox."""

import gzip
import os
import platform
import resource
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from dataclasses import asdict, dataclass
from pathlib import Path

from .archive import digest, git, require
from .registry import Registry, read, write


@dataclass(frozen=True)
class Budget:
    cpu: int = 300
    seconds: int = 360
    rss: int = 3 * 1024**3
    output: int = 128 * 1024**2
    rows: int = 500000


def usage(group: int):
    rss = cpu = 0
    for file in Path("/proc").glob("[0-9]*/stat"):
        try:
            row = file.read_text().rsplit(")", 1)[1].split()
            if int(row[2]) == group:
                rss += int(row[21]) * os.sysconf("SC_PAGE_SIZE")
                cpu += sum(map(int, row[11:15])) / os.sysconf("SC_CLK_TCK")
        except (OSError, IndexError):
            continue
    return rss, cpu


def tally(folder, budget):
    size = rows = 0
    for p in folder.rglob("*"):
        if not p.is_file():
            continue
        size += p.stat().st_size
        require(size <= budget.output, "output budget")
        if p.name.endswith((".jsonl", ".jsonl.gz", ".csv", ".csv.gz")):
            with (gzip.open if p.suffix == ".gz" else open)(p, "rb") as f:
                while line := f.readline(8 * 1024 * 1024 + 1):
                    require(len(line) <= 8 * 1024 * 1024, "record size")
                    rows += 1
                    require(rows <= budget.rows, "row budget")
    return {"bytes": size, "physical_lines": rows}


def execute(cmd, cwd, log, budget=Budget()):
    require(not sys.flags.optimize and not os.environ.get("PYTHONOPTIMIZE"), "assertions required")
    argv = [sys.executable if a == "python" and i == 0 else a for i, a in enumerate(cmd)]

    def limits():
        resource.setrlimit(resource.RLIMIT_CPU, (budget.cpu, budget.cpu + 1))
        resource.setrlimit(resource.RLIMIT_FSIZE, (budget.output, budget.output))

    start = time.monotonic()
    peak = 0
    with log.open("xb") as stream:
        env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "PYTHONPATH"))}
        env.update(PYTHONDONTWRITEBYTECODE="1", PYTHONHASHSEED="0", GIT_NO_REPLACE_OBJECTS="1")
        proc = subprocess.Popen(
            argv,
            cwd=cwd,
            stdout=stream,
            stderr=subprocess.STDOUT,
            start_new_session=True,
            env=env,
            preexec_fn=limits,
        )
        try:
            while True:
                done, status, ru = os.wait4(proc.pid, os.WNOHANG)
                if done:
                    proc.returncode = os.waitstatus_to_exitcode(status)
                    break
                rss, cpu = usage(proc.pid)
                peak = max(peak, rss)
                require(time.monotonic() - start <= budget.seconds, "elapsed time")
                require(cpu <= budget.cpu and peak <= budget.rss, "cpu or memory")
                time.sleep(0.08)
        finally:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            proc.wait()
    elapsed = time.monotonic() - start
    peak = max(peak, ru.ru_maxrss * 1024)
    cpu = ru.ru_utime + ru.ru_stime
    raw = log.read_bytes()
    require(proc.returncode == 0, f"{cmd} returned {proc.returncode}: {raw[-1500:]!r}")
    require(
        cpu <= budget.cpu and peak <= budget.rss and elapsed <= budget.seconds, "process budget"
    )
    return dict(command=cmd, seconds=elapsed, cpu=cpu, rss_bytes=peak, log_sha256=digest(raw))


def artifacts(folder):
    return {
        str(p.relative_to(folder)): digest(p.read_bytes())
        for p in sorted(folder.rglob("*"))
        if p.is_file() and p != folder / "receipt.json"
    }


def run(r: Registry, sid, action, out: Path, *, cff=None, browser=None):
    out = out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    spec = r.units[sid]
    require(spec[action], "no " + action + " registered for " + sid)
    limits = Budget()
    receipt = dict(
        schema="receipt-2",
        study=sid,
        action=action,
        status="INCOMPLETE",
        budget=asdict(limits),
        identity=r.pins[sid]["identity"],
        python=platform.python_version(),
        platform=platform.platform(),
        revision=git("rev-parse", "HEAD", root=r.root).decode().strip(),
        steps=[],
        assessment="self-check",
    )
    try:
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "workspace"
            receipt["projection"] = r.stage(dest, [sid])
            if action == "experiment" and sid in ("phase-3", "phase-4", "r3-001"):
                # Never let pre-existing tables satisfy a producer's coverage obligation.
                for p in (dest / "datasets" / sid).glob("*.gz"):
                    p.unlink()
                (dest / "datasets" / sid / "manifest.json").unlink()
            for i, cmd in enumerate(spec[action]):
                args = [v.format(out=out, cff=cff or "", browser=browser or "") for v in cmd]
                require(all(args), "missing --cff or --browser")
                step = execute(args, dest, out / f"{i:02}.log", limits)
                receipt["steps"].append(step)
                tally(out, limits)
            if action == "experiment":
                generated = dest / "generated"
                if not generated.exists() and sid in (
                    "phase-1",
                    "phase-2",
                    "phase-3",
                    "phase-4",
                    "r4-001",
                    "r3-001",
                ):
                    generated = dest / "datasets" / sid
                if sid == "r3-001":
                    require(
                        read(generated / "calibration.json")["decision"].startswith("execute_"),
                        "pilot only",
                    )
                if sid in ("phase-3", "phase-4") or sid in (
                    "r3-001",
                    "r3-002",
                    "r3-003",
                    "r3-004",
                    "r3-005",
                ):
                    from .integrity import replay_rows

                    receipt["matched_primary_rows"] = replay_rows(
                        r, sid, generated, receipt["projection"]
                    )
                if generated.exists():
                    target = out / "product"
                    for p in generated.rglob("*"):
                        if not p.is_file():
                            continue
                        k = str(p.relative_to(dest))
                        if (
                            k in r.owners
                            and r.get(sid, k) == p.read_bytes()
                            and not p.name.endswith((".csv.gz", ".jsonl.gz"))
                        ):
                            continue
                        q = target / p.relative_to(generated)
                        q.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copyfile(p, q)
            receipt.update(tally(out, limits), status="PASS")
    except Exception as error:
        receipt["failure"] = str(error)[:2000]
        raise
    finally:
        receipt["artifacts"] = artifacts(out)
        write(out / "receipt.json", receipt)
    return receipt
