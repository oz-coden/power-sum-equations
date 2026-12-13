"""Versioned study graph, stable input names and relocatable physical storage."""

from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path

from .core import BASE, ROOT, SERIES, digest, git, require
from .sources import restore_sources
from .strict import canonical_json_bytes, load_json


def read(path: Path) -> dict:
    return load_json(path.read_bytes(), require_object=True, source=str(path))


def write(path: Path, value):
    import json

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )


def relative(name: str) -> Path:
    require(
        type(name) is str
        and name
        and "\\" not in name
        and not name.startswith("/")
        and not any(s in ("", ".", "..", ".git") for s in name.split("/")),
        f"illegal path {name}",
    )
    return Path(name)


def local(root, name):
    p = root / relative(name)
    require(p.resolve() == p and p.is_file(), f"missing or aliased resource {name}")
    return p


def sha(value):
    return digest(canonical_json_bytes(value))


class Registry:
    def __init__(self, root=ROOT, *, refresh=False):
        self.root = Path(root).resolve()
        index = read(self.root / "registry/locations.json")
        self.units = {}
        self.owners = {}
        self.paths = {}
        self.pins = {}
        self.index = index
        for sid, file in index.items():
            require(re.fullmatch("[a-z][a-z0-9-]{0,62}", sid), sid)
            path = local(self.root, file)
            require(sid != "all", "reserved study ID")
            unit = read(path)
            if sid != "shared" and sid not in SERIES:
                # Authors declare each executable once. All roles use the same pair.
                require(not {"producer", "oracle", "check"} & unit.keys(), "derived command fields")
                (command,) = unit["experiment"]
                verify = unit["results"]["verify"]
                unit.update(
                    check=[command, verify], producer=[entry(command)], oracle=[entry(verify)]
                )
            require(
                set(unit)
                == {
                    "id",
                    "version",
                    "requires",
                    "resources",
                    "check",
                    "experiment",
                    "browser",
                    "package",
                    "oracle",
                    "producer",
                    *([] if sid == "shared" else ["results"]),
                },
                file,
            )
            require(unit["id"] == sid and re.fullmatch(r"[1-9]\d*\.\d+\.\d+", unit["version"]), sid)
            require(
                type(unit["requires"]) is list
                and len(set(unit["requires"])) == len(unit["requires"]),
                sid,
            )
            require(type(unit["resources"]) is dict and unit["resources"], sid)
            for group in ("check", "experiment", "browser"):
                require(
                    type(unit[group]) is list
                    and all(
                        type(cmd) is list and cmd and all(type(a) is str and a for a in cmd)
                        for cmd in unit[group]
                    ),
                    group,
                )
            for group in ("package", "oracle", "producer"):
                require(
                    type(unit[group]) is list and all(p in unit["resources"] for p in unit[group]),
                    group,
                )
            for key, name in unit["resources"].items():
                relative(key)
                target = local(path.parent, name)
                require(key not in self.owners and target not in self.paths, f"ambiguous {key}")
                self.paths[target] = key
                self.owners[key] = sid
            if sid != "shared":
                validate_plan(unit)
                from .contract import check_plan

                check_plan(unit)
            self.units[sid] = unit
        self.files = {v: k for k, v in self.paths.items()}
        lock = {} if refresh else read(self.root / "registry/lock.json")
        visiting = set()

        def pin(sid):
            if sid in self.pins:
                return self.pins[sid]["identity"]
            require(
                sid in self.units and sid not in visiting, f"unknown dependency or cycle: {sid}"
            )
            visiting.add(sid)
            unit = self.units[sid]
            refs = {s: pin(s) for s in unit["requires"]}
            spec = {k: v for k, v in unit.items() if k != "resources"}
            hashes = {
                k: (digest(self.files[k].read_bytes()) if refresh else lock[sid]["files"][k])
                for k in unit["resources"]
            }
            require(all(re.fullmatch("[a-f0-9]{64}", h) for h in hashes.values()), sid)
            ident = {"version": unit["version"], "sha256": sha([spec, refs, hashes])}
            self.pins[sid] = dict(identity=ident, dependencies=refs, files=hashes)
            visiting.remove(sid)
            return ident

        for sid in self.units:
            pin(sid)
        if refresh:
            write(self.root / "registry/lock.json", self.pins)
        else:
            require(lock == self.pins, "lock mismatch")

    def closure(self, ids):
        selected = set()

        def visit(s):
            require(s in self.units, s)
            if s in selected:
                return
            selected.add(s)
            for dep in self.units[s]["requires"]:
                visit(dep)

        for sid in ids:
            visit(sid)
        return selected

    def resolve(self, consumer, key, identity):
        owner = self.owners[key]
        require(owner in self.closure([consumer]), "undeclared input " + key)
        require(identity == self.pins[owner]["identity"], "unlocked dependency " + owner)
        raw = local(self.root, str(self.files[key].relative_to(self.root))).read_bytes()
        require(digest(raw) == self.pins[owner]["files"][key], key)
        return raw

    def get(self, sid, key):
        return self.resolve(sid, key, self.pins[self.owners[key]]["identity"])

    def route(self, changed, previous=None):
        """Select affected owners and consumers. Unclassified edits require a full run."""
        all_ids = sorted(self.units.keys() - {"shared"})
        owners = {str(k.relative_to(self.root)): self.owners[v] for k, v in self.paths.items()}
        owners.update({path: sid for sid, path in self.index.items()})
        paths = set(changed)
        touched = set()
        if "registry/lock.json" in paths or "registry/locations.json" in paths:
            if previous is None:
                return all_ids
            pins, locations = previous
            if (
                set(pins) != set(locations)
                or pins.keys() - self.pins.keys()
                or any(
                    pins[s].get("dependencies", {}).keys() != self.pins[s]["dependencies"].keys()
                    for s in pins
                )
            ):
                return all_ids
            touched.update(
                s
                for s in self.units
                if pins.get(s) != self.pins[s] or locations.get(s) != self.index[s]
            )
            paths.difference_update({"registry/lock.json", "registry/locations.json"})
        touched.update(owners.get(path, "shared") for path in paths)
        if not touched or "shared" in touched:
            return all_ids
        return [s for s in all_ids if self.closure([s]) & touched]

    def affected(self, base):
        if not base:
            return self.route([])
        try:
            start = git("merge-base", base, "HEAD", root=self.root).decode().strip()
            changed = (
                git("diff", "--name-only", "-z", "--no-renames", start, "HEAD", root=self.root)
                .decode()
                .split("\0")[:-1]
            )
            if not git("ls-tree", "--name-only", start, "registry", root=self.root):
                return self.route([])
            previous = [
                load_json(
                    git("show", start + ":registry/" + key + ".json", root=self.root),
                    require_object=True,
                )
                for key in ("lock", "locations")
            ]
            return self.route(changed, previous)
        except (subprocess.CalledProcessError, ValueError, KeyError, AttributeError, TypeError):
            return self.route([])

    def batches(self, ids):
        """Bound CI setup work and balance jobs by the number of registered commands."""

        def cost(s):
            return len(self.units[s]["check"]) + len(self.units[s]["browser"])

        groups = [[] for _ in range(min(len(ids), 4))]
        for sid in sorted(ids, key=cost, reverse=True):
            min(groups, key=lambda g: sum(map(cost, g))).append(sid)
        return [" ".join(g) for g in groups]

    def stage(self, dest: Path, ids, *, history=True):
        dest.mkdir(exist_ok=False, parents=True)
        selected = self.closure(ids)
        for sid in sorted(selected):
            for key in self.units[sid]["resources"]:
                path = dest / key
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open("xb") as stream:
                    stream.write(self.get(sid, key))
        if history:
            git("init", "-q", root=dest)
            objects = (
                git("rev-parse", "--path-format=absolute", "--git-path", "objects", root=self.root)
                .decode()
                .strip()
            )
            (dest / ".git/objects/info/alternates").write_text(objects + "\n")
            git("add", "-f", ".", root=dest)
            tree = git("write-tree", root=dest).decode().strip()
            env = dict(os.environ)
            for role in ("AUTHOR", "COMMITTER"):
                env.update(
                    {
                        f"GIT_{role}_NAME": "Study projection",
                        f"GIT_{role}_EMAIL": "lab@localhost",
                        f"GIT_{role}_DATE": "2000-01-01T00:00:00Z",
                    }
                )
            # Only the established studies cite earlier Git objects in their results.
            parent = ["-p", BASE] if selected.intersection(SERIES) else []
            head = subprocess.check_output(
                ["git", "commit-tree", tree, *parent, "-m", "Reproducible V2 inputs"],
                env=env,
                cwd=dest,
                text=True,
            ).strip()
            git("update-ref", "HEAD", head, root=dest)
            packed = dest / "verification/evidence/r3-001/source-objects.json.gz"
            if packed.is_file():
                restore_sources(dest, packed.read_bytes())
            return head


def entry(cmd):
    require(cmd[0] == "python", "Python entry point required")
    require(len(cmd) >= 2, "missing entry")
    if cmd[1] == "-m":
        require(len(cmd) >= 3, "missing module")
        require(re.fullmatch(r"\w+(\.\w+)*", cmd[2]), "module")
        return cmd[2].replace(".", "/") + ".py"
    require(not cmd[1].startswith("-") and cmd[1].endswith(".py"), "script")
    return str(relative(cmd[1]))


def validate_plan(u):
    sid = u["id"]
    plan = u["results"]
    for name in ("check", "browser", "handoff"):
        items = plan[name]
        require(type(items) is list and len(set(items)) == len(items), name)
        for p in items:
            relative(p)
    files = plan["files"]
    require(type(files) is dict and files and set(plan["handoff"]) <= files.keys(), sid)
    for p in files:
        relative(p)
    if sid in SERIES:
        method = {
            "phase-0": "stdout",
            "phase-5": "stdout",
            "phase-1": "snapshot",
            "phase-2": "snapshot",
            "r4-001": "boundary",
        }.get(sid, "tables")
        root = "datasets/" + sid if sid in ("r3-001", "r4-001") else "generated"
        require(
            plan["method"] == method
            and plan["root"] == root
            and all(files[p] == p.split(".", 1)[-1] for p in files),
            sid,
        )
        return
    require(
        set(plan) == {"method", "root", "files", "handoff", "check", "browser", "verify"}
        and plan["method"] == "oracle"
        and plan["root"] == "generated"
        and not plan["handoff"],
        "new studies require an independent oracle",
    )
    require(
        all(t in ("integers", "integer", "object") for t in files.values()), "unknown output type"
    )
    require(
        not any(k.startswith("generated/") for k in u["resources"]), "reserved results directory"
    )
