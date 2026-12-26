"""Execute the registered steps and publish a checked run or an incomplete receipt."""

import platform
import tempfile
import time
from dataclasses import asdict
from pathlib import Path

from .contract import params_for, steps_for
from .core import digest, require
from .evidence import added, validate_run
from .execution import RECEIPT_SCHEMA, Budget, files, identity, isolated, record_step, seal, tally
from .registry import Registry


def run(r: Registry, sid, action, out: Path, *, cff=None, browser=None):
    from uuid import uuid4

    from .products import validate
    from .registry import sha

    started = time.monotonic()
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
        schema=RECEIPT_SCHEMA,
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
                for key in definition.preserve:
                    dest = out / "handoff" / Path(key).relative_to(plan["root"])
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_bytes(produced[key])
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
            elif action == "check" and plan["method"] == "oracle":
                for key, raw in transfer.items():
                    target = out / "check-product" / Path(key).relative_to(plan["root"])
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with target.open("xb") as stream:
                        stream.write(raw)
            validate_run(out, z, steps, action, sid, plan)
            require("binding.json" not in files(out), "reserved evidence")
            z.update(tally(out, limits), status="PASS")
    except Exception as error:
        z["failure"] = str(error)[:2000]
        raise
    finally:
        z["elapsed_seconds"] = time.monotonic() - started
        seal(out, z)
    return z
