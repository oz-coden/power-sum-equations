"""Linux process supervision for trusted research programs, not a security sandbox."""

import gzip
import json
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
from .contract import params_for, steps_for
from .evidence import added, validate_run
from .registry import Registry, write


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


def execute(cmd, cwd, log, budget=Budget(), *, permitted=None):
    require(not sys.flags.optimize and not os.environ.get("PYTHONOPTIMIZE"), "assertions required")
    argv = [sys.executable if a == "python" and i == 0 else a for i, a in enumerate(cmd)]

    if permitted is not None:
        require(cmd[0] == "python", "formal role requires Python")
        argv = [
            sys.executable,
            "-I",
            "-S",
            "-B",
            str(Path(__file__).with_name("launch.py")),
            json.dumps(permitted),
            *cmd[1:],
        ]

    def limits():
        resource.setrlimit(resource.RLIMIT_CPU, (budget.cpu, budget.cpu + 1))
        resource.setrlimit(resource.RLIMIT_FSIZE, (budget.output, budget.output))

    start = time.monotonic()
    peak = 0
    with log.open("xb") as stream:
        env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "PYTHONPATH"))}
        env.update(
            PYTHONNOUSERSITE="1",
            PYTHONDONTWRITEBYTECODE="1",
            PYTHONHASHSEED="0",
            GIT_NO_REPLACE_OBJECTS="1",
        )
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
    return dict(
        command=cmd,
        exit_code=proc.returncode,
        seconds=elapsed,
        cpu=cpu,
        rss_bytes=peak,
        log_sha256=digest(raw),
    )


def files(folder, *, workspace=False):
    found = {}
    require(folder.is_dir() and not folder.is_symlink(), str(folder))
    for path in folder.rglob("*"):
        rel = path.relative_to(folder)
        if workspace and rel.parts[0] == ".git":
            continue
        require(not path.is_symlink(), f"aliased file {rel}")
        if path.is_dir():
            continue
        require(path.is_file(), str(rel))
        found[str(rel)] = digest(path.read_bytes())
    return found


def artifacts(folder):
    return {k: v for k, v in files(folder).items() if k != "receipt.json"}


def sidecar(z, step):
    """Keep a per-command record independent of the aggregate receipt."""
    from .registry import sha

    return {
        "action": z.get("action", "historical"),
        "run_id": z["run_id"],
        "revision": z["revision"],
        "subject": z.get("study", z.get("group")),
        "projection": z.get("projection", z.get("commit")),
        "step_sha256": sha(step),
    }


def record_step(out, z, step):
    write(out / (step["log"] + ".json"), sidecar(z, step))
    z["steps"].append(step)


def seal(out, z):
    from .registry import sha

    if z["status"] == "PASS":
        write(out / "binding.json", {"sha256": sha([z, artifacts(out)])})
    z["artifacts"] = artifacts(out)
    write(out / "receipt.json", z)


def revision(r):
    return git("rev-parse", "HEAD", root=r.root).decode().strip()


def identity(r, sid):
    from .registry import sha

    unit = r.units[sid]
    return dict(
        study=sid,
        identity=r.pins[sid]["identity"],
        revision=revision(r),
        plan_sha256=sha(unit),
        inputs={s: r.pins[s]["identity"] for s in sorted(r.closure([sid]))},
        programs={
            role: {k: r.pins[sid]["files"][k] for k in unit[role]}
            for role in ("producer", "oracle")
        },
    )


def isolated(base, projection, fixed, cmd, log, *, outputs=(), handoff=None, permitted=None):
    """Never launch a program in the reference tree. Only explicit outputs may change."""
    with tempfile.TemporaryDirectory() as td:
        dest = Path(td) / "workspace"
        shutil.copytree(base, dest, symlinks=True)
        require(files(dest, workspace=True) == fixed, "staging changed")
        for name in set(outputs) | set(handoff or {}):
            (dest / name).unlink(missing_ok=True)
        for name, raw in (handoff or {}).items():
            path = dest / name
            path.parent.mkdir(exist_ok=True, parents=True)
            with path.open("xb") as f:
                f.write(raw)
        before = files(dest, workspace=True)

        def head():
            require(
                git("rev-parse", "HEAD", root=dest).decode().strip() == projection,
                "projection changed",
            )

        head()
        info = execute(cmd, dest, log, permitted=permitted)
        head()
        after = files(dest, workspace=True)
        require(
            {k: v for k, v in after.items() if k not in outputs}
            == {k: v for k, v in before.items() if k not in outputs},
            f"fixed input or undeclared output: {[k for k in before.keys() | after.keys() if before.get(k) != after.get(k) and k not in outputs][:4]}",
        )
        generated = {k: (dest / k).read_bytes() for k in outputs}
        require(all(generated.values()), "empty output")
        return info, generated


def run(r: Registry, sid, action, out: Path, *, cff=None, browser=None):
    from uuid import uuid4

    from .products import validate
    from .registry import sha

    out = out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    spec = r.units[sid]
    plan = spec["results"]
    require(spec[action], "no " + action + " registered for " + sid)
    from .integrity import roles_for

    roles = roles_for(r, sid)
    params = params_for(out, cff, browser)
    steps = steps_for(spec, action, params)
    limits = Budget()
    z = dict(
        schema="receipt-4",
        run_id=uuid4().hex,
        action=action,
        status="INCOMPLETE",
        budget=asdict(limits),
        **identity(r, sid),
        python=platform.python_version(),
        platform=platform.platform(),
        params=params,
        steps=[],
        assessment="self-check",
    )
    try:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / "inputs"
            proj = z["projection"] = r.stage(base, [sid])
            fixed = files(base, workspace=True)
            outputs = {plan["root"] + "/" + k for k in plan["files"]}
            if plan["root"] == "generated":
                require(not any(k.startswith("generated/") for k in fixed), "output collision")
            transfer = {}
            for i, definition in enumerate(steps):
                args = definition.command
                allowed = definition.outputs
                prev = files(out)
                name = definition.log
                step, produced = isolated(
                    base,
                    proj,
                    fixed,
                    args,
                    out / name,
                    outputs=allowed,
                    handoff=transfer,
                    permitted=roles.get(definition.role),
                )
                step["evidence"] = added(out, prev, definition)
                if sid == "phase-4" and action == "experiment" and i == 0:
                    (out / "handoff").mkdir()
                    (out / "handoff/manifest.json").write_bytes(produced["generated/manifest.json"])
                if definition.stdout:
                    produced = {definition.stdout: (out / name).read_bytes()}
                step.update(
                    log=name,
                    role=definition.role,
                    run_id=z["run_id"],
                    received=sha({k: digest(v) for k, v in transfer.items()}),
                    emitted={k: digest(v) for k, v in produced.items()},
                )
                record_step(out, z, step)
                transfer.update(produced)
                if (
                    action == "experiment"
                    and i + 1 < len(spec[action])
                    and plan["method"] != "stdout"
                ):
                    require(
                        set(transfer) == {plan["root"] + "/" + p for p in plan["handoff"]},
                        "intermediate set",
                    )
                tally(out, limits)
            if action == "experiment":
                require(set(transfer) == outputs, "incomplete product")
                for key, raw in transfer.items():
                    p = out / "product" / Path(key).relative_to(plan["root"])
                    p.parent.mkdir(parents=True, exist_ok=True)
                    with p.open("xb") as f:
                        f.write(raw)
                tally(out, limits)
                z["validation"] = validate(
                    r, sid, out, proj, base, fixed, create=True, params=params
                )
                z["matched_primary_rows"] = z["validation"]["primary"]
            elif action == "check" and plan["method"] == "oracle":
                for key, raw in transfer.items():
                    target = out / "check-product" / Path(key).relative_to(plan["root"])
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with target.open("xb") as stream:
                        stream.write(raw)
            validate_run(out, z, steps, action, sid, limits, plan)
            require("binding.json" not in files(out), "reserved evidence")
            z.update(tally(out, limits), status="PASS")
    except Exception as error:
        z["failure"] = str(error)[:2000]
        raise
    finally:
        seal(out, z)
    return z
