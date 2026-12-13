"""Compile registered commands to the same roles at launch and replay."""

import re
import string
from dataclasses import dataclass
from pathlib import Path

from .archive import require

FIELDS = {"out", "cff", "browser"}
RESERVED = {
    "receipt.json",
    "binding.json",
    "candidate.json",
    "expected.log",
    "verify.log",
    "product",
    "check-product",
    "handoff",
}


def resolve(command, params):
    require(type(command) is list and command, "command")
    result = []
    for word in command:
        require(type(word) is str and word and "\x00" not in word, "argument")
        for _, field, spec, conv in string.Formatter().parse(word):
            if field is not None:
                require(
                    field in FIELDS and not spec and not conv and "{" + field + "}" in word,
                    "unknown placeholder",
                )
                require(
                    type(params[field]) is str and Path(params[field]).is_absolute(),
                    "missing or relative " + field,
                )
        value = word.format_map(params)
        require(value and "\x00" not in value, "empty argument")
        result.append(value)
    return result


def params_for(out, cff=None, browser=None):
    def path(p):
        return str(Path(p).resolve()) if p else ""

    return dict(out=path(out), cff=path(cff), browser=path(browser))


def names_for(commands, names):
    """Assign each evidence path to its single owning command."""
    slots = [set() for _ in commands]
    for name in names:
        matches = []
        for i, c in enumerate(commands):
            if len(commands) == 1 or any(
                v.startswith("{out}/")
                and (name == v[6:] or name.startswith(v[6:].rstrip("/") + "/"))
                for v in c
            ):
                matches.append(i)
        require(len(matches) == 1, "missing or ambiguous evidence owner: " + name)
        slots[matches[0]].add(name)
    return slots


def check_plan(unit):
    plan = unit["results"]
    portable = {k: "/placeholder" for k in FIELDS}
    for group in ("check", "experiment", "browser"):
        commands = unit[group]
        for command in commands:
            resolve(command, portable)
        if group == "experiment":
            require(commands, "missing experiment")
            continue
        names = plan[group]
        require(not names or commands, "evidence requires a command")
        for name in names:
            first = name.split("/")[0]
            require(
                first not in RESERVED and not re.fullmatch(r"\d+\.log(?:\.json)?", first),
                "reserved evidence name",
            )
            require(not any(name.startswith(other + "/") for other in names), "overlapping paths")
        names_for(commands, names)
    for a in plan["browser"]:
        for b in plan["check"]:
            require(
                a != b and not a.startswith(b + "/") and not b.startswith(a + "/"),
                "overlapping roles",
            )
    if plan["method"] == "oracle":
        require(
            not any(
                "{" in c
                for cmd in (unit["experiment"][0], plan["verify"])
                for c in cmd[: 3 if cmd[1] == "-m" else 2]
            ),
            "variable entry",
        )
        for name in plan["files"]:
            require(
                not any(name.startswith(p + "/") for p in plan["files"]),
                "overlapping product paths",
            )


@dataclass(frozen=True)
class Step:
    log: str
    command: list
    role: str
    outputs: frozenset
    evidence: frozenset
    stdout: str = ""


def steps_for(unit, group, params):
    plan = unit["results"]
    root = plan["root"] + "/"
    products = {root + k for k in plan["files"]}
    handoff = {root + k for k in plan["handoff"]}
    commands = unit[group]
    slots = names_for(commands, plan.get(group, []))
    result = []
    for i, cmd in enumerate(commands):
        role = group
        outputs = set()
        stdout = ""
        if group == "experiment":
            role = "producer"
            if plan["method"] == "stdout":
                stdout = f"{root}{i:02}.json"
            elif unit["id"] == "phase-4":
                outputs = handoff if i == 0 else (products - handoff) | {root + "manifest.json"}
            elif i == 0:
                outputs = products
            else:
                role = "oracle"
        if group == "check" and plan["method"] == "oracle":
            role = "oracle" if i else "producer"
            if i == 0:
                outputs = products
        result.append(
            Step(
                f"{i:02}.log",
                resolve(cmd, params),
                role,
                frozenset(outputs),
                frozenset(slots[i]),
                stdout,
            )
        )
    return result


def required_files(steps, plan=None):
    result = {s.log + suffix for s in steps for suffix in ("", ".json")}
    for step in steps:
        result.update(step.evidence)
    if plan:
        if len(steps) > 1 and steps[0].outputs & steps[1].outputs:
            result.add("handoff/manifest.json")
        result.update("product/" + k for k in plan["files"])
        if plan["method"] == "oracle":
            result.update(("expected.log", "verify.log"))
    return result


def historical_steps(group, params):
    from .archive import ROOT
    from .registry import read

    plans = read(ROOT / "archive/workflows.json")
    baseline = read(ROOT / "lab/baseline.json")
    steps = []
    for sid in plans if group == "all" else [group]:
        for i, cmd in enumerate(plans[sid]["commands"]):
            role = f"historical/{sid}/{i}"
            template = [
                v.replace("$RUNNER_TEMP/cff-schema.json", "{cff}")
                .replace(
                    "$RUNNER_TEMP/chrome-headless-shell-linux64/chrome-headless-shell", "{browser}"
                )
                .replace("$RUNNER_TEMP", "{out}")
                for v in cmd
            ]
            steps.append(
                Step(
                    f"{sid}-{i}.log",
                    resolve(template, params),
                    role,
                    frozenset(),
                    frozenset(baseline[role]["files"]),
                )
            )
    return steps
