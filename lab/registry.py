"""Versioned study graph, stable input names and relocatable physical storage."""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

from .archive import BASE, ROOT, digest, git, require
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
            unit = read(path)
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
        raw = self.files[key].read_bytes()
        require(digest(raw) == self.pins[owner]["files"][key], key)
        return raw

    def get(self, sid, key):
        return self.resolve(sid, key, self.pins[self.owners[key]]["identity"])

    def route(self, changed):
        all_ids = set(self.units) - {"shared"}
        owners = {str(k.relative_to(self.root)): self.owners[v] for k, v in self.paths.items()}
        if not changed or any(owners.get(p, "shared") == "shared" for p in changed):
            return sorted(all_ids)
        return sorted(s for s in all_ids if self.closure([s]) & {owners[p] for p in changed})

    def stage(self, dest: Path, ids, *, history=True):
        dest.mkdir(exist_ok=False, parents=True)
        for sid in sorted(self.closure(ids)):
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
            head = subprocess.check_output(
                ["git", "commit-tree", tree, "-p", BASE, "-m", "Reproducible V2 inputs"],
                env=env,
                cwd=dest,
                text=True,
            ).strip()
            git("update-ref", "HEAD", head, root=dest)
            if (dest / "verification/import_r3_001_history.py").exists():
                subprocess.run(
                    [sys.executable, "verification/import_r3_001_history.py"],
                    cwd=dest,
                    check=True,
                    stdout=subprocess.DEVNULL,
                )
            return head
