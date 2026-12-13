"""Registered mathematics and independent arithmetic dependencies."""

import ast
import csv
import io
import json
import re
from importlib.util import resolve_name

from .core import SERIES, digest, require, unpack
from .registry import Registry
from .strict import load_json, load_jsonl, parse_csv

# These are reviewed non-arithmetic bytes. A familiar filename alone is insufficient.
COMMON = {
    "lab/strict.py": "f211743e381fe61cb55934ff75e81b49b08142ee5422cca374bcab5d1b66721e",
    "lab/__init__.py": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    "verification/__init__.py": "3fa7a8ce4ec7f7db533e1b6490364b0524e7f713f462fe29b87ac56742d19f09",
}


def graph(sources, producer, oracle, *, formal=False):
    import sys
    from pathlib import PurePosixPath

    modules = {}
    edges = {k: set() for k in sources}
    errors = {k: [] for k in sources}
    for k in sources:
        name = k[:-3].replace("/", ".").removesuffix(".__init__")
        require(name not in modules, "ambiguous Python module " + name)
        modules[name] = k
    imports = {k: [] for k in sources}
    for name, key in modules.items():
        tree = ast.parse(sources[key], filename=key)
        package = name if key.endswith("/__init__.py") else name.rpartition(".")[0]
        if package:
            imports[key].append((package, False, True))
        if not formal and re.fullmatch("experiments/r3_00[2-5].py", key):
            integration = {"pilot", "calibration", "execute"}
            tree.body = [
                n
                for n in tree.body
                if not isinstance(n, ast.FunctionDef) or n.name not in integration
            ]
            for fn in tree.body:
                if isinstance(fn, ast.FunctionDef):
                    require(
                        not any(
                            isinstance(n, ast.Name) and n.id in integration for n in ast.walk(fn)
                        ),
                        key,
                    )
        aliases = {}
        for n in ast.walk(tree):
            if isinstance(n, ast.ImportFrom):
                for a in n.names:
                    aliases[a.asname or a.name] = (n.module or "") + "." + a.name
            if isinstance(n, ast.Import):
                for a in n.names:
                    aliases[a.asname or a.name] = a.name
        for n in ast.walk(tree):
            # Only reviewed legacy launchers may configure the import system.
            if (
                isinstance(n, ast.ImportFrom)
                and n.module == "sys"
                and any(
                    a.name in {"path", "meta_path", "path_hooks", "path_importer_cache", "*"}
                    for a in n.names
                )
            ):
                errors[key].append("import configuration alias")
            if formal:
                if isinstance(n, ast.Attribute) and n.attr in {
                    "path",
                    "meta_path",
                    "path_hooks",
                    "path_importer_cache",
                }:
                    if (
                        isinstance(n.value, ast.Name)
                        and aliases.get(n.value.id, n.value.id) == "sys"
                    ):
                        errors[key].append("import configuration")
                if isinstance(n, ast.Name) and n.id in {"__import__", "exec", "eval"}:
                    errors[key].append("dynamic code")
                if isinstance(n, ast.ImportFrom) and any(a.name == "*" for a in n.names):
                    errors[key].append("wildcard import")
            if isinstance(n, (ast.Assign, ast.AnnAssign)) and n.value is not None:
                expr = ast.unparse(n.value)
                first, sep, rest = expr.partition(".")
                resolved = aliases.get(first, first) + sep + rest
                if resolved in {
                    "sys.path",
                    "__import__",
                    "importlib.import_module",
                    "importlib",
                    "sys",
                }:
                    errors[key].append("unresolved loader or path alias")
            if (
                isinstance(n, ast.Call)
                and isinstance(n.func, ast.Name)
                and n.func.id == "getattr"
                and len(n.args) > 1
            ):
                if isinstance(n.args[1], ast.Constant) and n.args[1].value in {
                    "__import__",
                    "import_module",
                    "path",
                }:
                    errors[key].append("indirect import configuration")
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imports[key].extend((a.name, True, False) for a in node.names)
            if isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                if node.level:
                    mod = resolve_name("." * node.level + mod, package)
                imports[key].append((mod, True, bool(node.level)))
                imports[key].extend(
                    (mod + "." + a.name, False, bool(node.level)) for a in node.names
                )
            if isinstance(node, (ast.Assign, ast.AugAssign, ast.AnnAssign, ast.Delete)):
                if "sys.path" in ast.unparse(node).replace(" ", ""):
                    errors[key].append("mutable import path")
            if not isinstance(node, ast.Call):
                continue
            fn = ast.unparse(node.func)
            first, sep, rest = fn.partition(".")
            fn = aliases.get(first, first) + sep + rest
            if fn.startswith("sys.path."):
                # Only the legacy workspace and verification roots are modelled.
                if not (
                    not formal
                    and key.startswith(("experiments/", "verification/"))
                    and ast.unparse(node).replace(" ", "")
                    in (
                        "sys.path.insert(0,str(ROOT))",
                        "sys.path.insert(0,str(ROOT/'verification'))",
                    )
                ):
                    errors[key].append("unresolved sys.path")
            if fn.split(".")[-1] in ("import_module", "__import__"):
                if formal:
                    errors[key].append("dynamic import")
                arg = node.args[0] if node.args else None
                if (
                    isinstance(arg, ast.Constant)
                    and isinstance(arg.value, str)
                    and not arg.value.startswith(".")
                ):
                    imports[key].append((arg.value, True, False))
                else:
                    errors[key].append("dynamic import")
            if fn.split(".")[-1] in (
                "exec",
                "eval",
                "run_path",
                "run_module",
                "spec_from_file_location",
                "SourceFileLoader",
                "exec_module",
                "load_module",
            ):
                errors[key].append("unresolved execution " + fn)

    def walk(seeds):
        # Preserve the script's search root through transitive imports. Resolve
        # both module and file launches conservatively, including re-exports.
        seen = set()
        stack = [(k, str(PurePosixPath(k).parent).replace("/", ".")) for k in seeds]
        while stack:
            key, root = stack.pop()
            if (key, root) in seen:
                continue
            seen.add((key, root))
            require(not errors[key], (key, errors[key]))
            for mod, required, absolute in imports[key]:
                if not mod:
                    continue
                paths = {mod}
                if not absolute:
                    if root != ".":
                        paths.add(root + "." + mod)
                    if key.startswith("verification/"):
                        paths.add("verification." + mod)
                hits = {
                    p for p in paths if p in modules or any(n.startswith(p + ".") for n in modules)
                }
                if formal and mod.split(".")[0] in {"importlib", "runpy", "zipimport", "pkgutil"}:
                    raise ValueError("unsupported loader: " + mod)
                external = mod.split(".")[0] in sys.stdlib_module_names | (
                    set()
                    if formal
                    else {
                        "jsonschema",
                        "z3",
                        "playwright",
                        "yaml",
                    }
                )
                require(
                    len(hits) <= 1 and not (hits and external), ("ambiguous import", key, mod, hits)
                )
                require(hits or not required or external, ("undeclared import", key, mod))
                for path in hits:
                    while path:
                        if path in modules and modules[path] != key:
                            edges[key].add(modules[path])
                            stack.append((modules[path], root))
                        path = path.rpartition(".")[0]
        return {k for k, _ in seen}

    left, right = walk(producer), walk(oracle)
    shared = left & right
    for k in shared:
        require(COMMON.get(k) == digest(sources[k]), "shared arithmetic: " + k)
    require(
        not any(k.startswith(("experiments/", "powersum/", "operations/")) for k in right),
        "oracle depends on production",
    )
    require(
        not any(
            k.startswith(("verification/", "operations/"))
            for k in walk({p for p in sources if p.startswith("powersum/")})
        ),
        "reverse dependency",
    )
    if formal:
        return {
            key: {k: digest(sources[k]) for k in sorted(paths)}
            for key, paths in (("producer", left), ("oracle", right))
        }
    return dict(
        modules=len(sources),
        producer=len(left),
        oracle=len(right),
        edges=sum(map(len, edges.values())),
    )


def roles_for(r, sid):
    if sid in SERIES:
        return {}
    unit = r.units[sid]
    allowed = r.closure([sid])
    for k, owner in r.owners.items():
        if owner in allowed:
            require(not k.endswith((".pyc", ".so", ".pyd", ".pth")), "unsupported loader artifact")
    values = {
        k: r.get(sid, k) for k, owner in r.owners.items() if owner in allowed and k.endswith(".py")
    }
    return graph(values, set(unit["producer"]), set(unit["oracle"]), formal=True)


def independence(r):
    """Resolve module names within actual projections, never unrelated directories."""
    fixed = r.closure(SERIES)
    sources = {
        k: r.get(owner, k) for k, owner in r.owners.items() if owner in fixed and k.endswith(".py")
    }
    roles = {
        name: {p for sid in fixed for p in r.units[sid][name]} for name in ("producer", "oracle")
    }
    info = graph(sources, **roles)
    for sid in r.units.keys() - fixed:
        roles_for(r, sid)
    return dict(info, additional_studies=len(r.units.keys() - fixed))


def compare(r: Registry):
    results = {}
    # One static reference for the established data, proofs and correction records.
    fixed = r.closure(SERIES)
    assets = {
        key: digest(r.get(owner, key))
        for key, owner in r.owners.items()
        if owner in fixed
        and key.startswith(("datasets/", "research/", "formal/", "verification/evidence/"))
        and not key.endswith(".py")
    }
    for sid in SERIES:
        prefix = f"datasets/{sid}/"
        if prefix + "manifest.json" not in r.files:
            continue
        manifest = load_json(r.get(sid, prefix + "manifest.json"))
        for item in manifest.get("datasets", []):
            key = sid + "/" + item["id"]
            require(key not in results, key)
            body = unpack(r.get(sid, prefix + item["path"]))
            alternate = unpack(r.get(sid, prefix + item["csv"]))
            require(digest(body) == item["sha256"], key)
            if "csv_sha256" in item:
                require(digest(alternate) == item["csv_sha256"], key)
            fields = item["fields"]
            rows = load_jsonl(body, max_records=200000)
            require(type(item["rows"]) is int and len(rows) == item["rows"], key)
            require(all(set(row) <= set(fields) for row in rows), key)
            previous = csv.field_size_limit(16 * 1024 * 1024)
            try:
                _, encoded = parse_csv(alternate, expected_header=fields, max_rows=200000)
            finally:
                csv.field_size_limit(previous)
            require(len(encoded) == len(rows), key)
            results[key] = dict(
                rows=len(rows), jsonl=digest(body), csv=digest(alternate), fields=fields
            )
    require(
        len(results) == 64 and sum(i["rows"] for i in results.values()) == 280726, "dataset census"
    )
    claims = list(
        csv.DictReader(
            io.StringIO(r.get("phase-5", "research/phase-5/proposition-catalogue.csv").decode())
        )
    )
    ids = [c["proposition_id"] for c in claims]
    require(len(set(ids)) == len(ids) == 56, "global propositions")
    for sid in SERIES[6:]:
        local = load_json(r.get(sid, f"research/{sid}/result-registry.json"))
        ids.extend(n["id"] for n in local["nodes"] if re.fullmatch("R3-00[1-5]-P[0-9]{2}", n["id"]))
    require(len(set(ids)) == len(ids) == 87, "proposition inventory")
    from .registry import sha

    return dict(
        reference_sha256=sha(assets), datasets=results, primary_rows=280726, propositions=ids
    )


def replay_rows(r, sid, folder, projection):
    """Ordered, typed record equality. Keep work counts, limits, statuses and all witnesses."""

    prefix = f"datasets/{sid}/"
    old = load_json(r.get(sid, prefix + "manifest.json"))
    new = load_json((folder / "manifest.json").read_bytes())
    impl = next(k for k in ["implementation_sha", "source_sha"] if k in old)
    require(new[impl] == projection, "wrong generation revision")
    from .tables import contract

    contract(r, sid, old, new, folder, projection)
    return compare_records(r, sid, folder, old, new, impl)


def compare_records(r, sid, folder, old, new, impl):
    import math

    from .tables import pools

    prefix = f"datasets/{sid}/"
    timings = {
        "cpu_seconds",
        "phases_seconds",
        "total_seconds",
        "checkpoint_seconds",
        "condition_certificate_check_seconds",
        "condition_certificate_generation_seconds",
        "independent_replay_seconds",
        "save_seconds",
        "search_seconds",
        "serialization_seconds",
        "forward_seconds",
        "inverse_seconds",
        "condition_check_seconds",
        "condition_generation_seconds",
        "verification_seconds",
        "greedy_seconds",
        "root_seconds",
    }

    def normalize(row, manifest):
        for k in ("implementation_sha", "input_hash"):
            if k in row:
                require(row[k] == manifest[impl if k == "implementation_sha" else k], k)
                row[k] = "<bound>"
        for block in [row, row.get("result")]:
            if type(block) is not dict:
                continue
            for k in timings & block.keys():

                def clock(value, k=k):
                    require(type(value) in [float, int] and math.isfinite(value) and value >= 0, k)
                    return "<measured>"

                value = block[k]
                block[k] = (
                    {n: clock(v) for n, v in value.items()}
                    if isinstance(value, dict)
                    else clock(value)
                )
        return row

    def csv_rows(payload, spec):
        raw = unpack(payload)
        if "csv_sha256" in spec:
            require(digest(raw) == spec["csv_sha256"], spec["csv"])
        previous = csv.field_size_limit(16 * 1024 * 1024)
        try:
            _, records = parse_csv(raw, expected_header=spec["fields"], max_rows=200000)
        finally:
            csv.field_size_limit(previous)
        require(len(records) == spec["rows"], spec["csv"])
        return records

    def csv_values(row, manifest):
        # Preserve text exactly except for measured columns and the structured
        # inverse-validation result, which carries its own nested clocks.
        for k in timings & row.keys():
            if row[k] == "":
                del row[k]  # Sparse timing column, distinct from a measured zero.
            else:
                row[k] = load_json(row[k])
        if "result" in row:
            row["result"] = load_json(row["result"], require_object=True)
        return normalize(row, manifest)

    def check_csv(a, b):
        before = csv_rows(r.get(sid, prefix + a["csv"]), a)
        after = csv_rows((folder / b["csv"]).read_bytes(), b)
        structured = "result" in a["fields"]
        for pos, (x, y) in enumerate(zip(before, after, strict=True), 1):
            left, right = csv_values(x, old), csv_values(y, new)
            require(left == right, (a["csv"], pos))
            if structured:
                require(
                    json.dumps(left, sort_keys=True) == json.dumps(right, sort_keys=True),
                    (a["csv"], pos),
                )

    total = 0
    for a, b in zip(old["datasets"] + pools(old), new["datasets"] + pools(new), strict=True):
        for k in ("id", "rows", "fields", "path", "csv"):
            require(a[k] == b[k], k)
        check_csv(a, b)
        before = unpack(r.get(sid, prefix + a["path"]))
        after = unpack((folder / a["path"]).read_bytes())
        require(digest(after) == b["sha256"], a["path"])
        n = 0
        for x, y in zip(before.split(b"\n"), after.split(b"\n"), strict=True):
            if not x and not y:
                continue
            n += 1
            if x == y and b"implementation_sha" not in x and b"input_hash" not in x:
                continue
            left, right = normalize(load_json(x), old), normalize(load_json(y), new)
            if left != right or any(type(v) is not type(right[k]) for k, v in left.items()):
                raise ValueError((a["id"], n, [k for k in left if left[k] != right.get(k)]))
            # JSON distinguishes booleans from numbers, even in nested values.
            require(
                json.dumps(left, sort_keys=True) == json.dumps(right, sort_keys=True), (a["id"], n)
            )
        require(n == a["rows"], a["id"])
        if a in old["datasets"]:
            total += n
    return total
