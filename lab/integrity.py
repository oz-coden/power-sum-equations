"""Independent migration comparisons and static dependency checks."""

import ast
import csv
import gzip
import io
import json
import re
from importlib.util import resolve_name

from .archive import SERIES, digest, require, validate
from .registry import Registry
from .strict import load_json, load_jsonl, parse_csv


def graph(sources, producer, oracle):
    modules = {p[:-3].replace("/", ".").removesuffix(".__init__"): p for p in sources}
    edges = {k: set() for k in sources}

    def connect(key, mod):
        if not mod:
            return
        if mod in modules:
            edges[key].add(modules[mod])
        if "." not in mod and "verification." + mod in modules:
            edges[key].add(modules["verification." + mod])
        if "." in mod:
            connect(key, mod.rpartition(".")[0])

    for name, key in modules.items():
        tree = ast.parse(sources[key], filename=key)
        # The pilot compares both results before authorizing a run. It is an
        # integration entry point and cannot be called by a production kernel.
        if re.fullmatch("experiments/r3_00[2-5].py", key):
            tree.body = [
                n
                for n in tree.body
                if not isinstance(n, ast.FunctionDef)
                or n.name not in ("pilot", "calibration", "execute")
            ]
            for fn in tree.body:
                if isinstance(fn, ast.FunctionDef):
                    require(
                        not any(
                            isinstance(n, ast.Name) and n.id in ("pilot", "calibration", "execute")
                            for n in ast.walk(fn)
                        ),
                        key,
                    )
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    connect(key, alias.name)
            if isinstance(node, ast.ImportFrom):
                module = node.module or ""
                if node.level:
                    module = resolve_name(
                        "." * node.level + module,
                        name if key.endswith("__init__.py") else name.rpartition(".")[0],
                    )
                connect(key, module)
                for a in node.names:
                    connect(key, module + "." + a.name)
            if isinstance(node, ast.Call) and (
                getattr(node.func, "id", None) == "__import__"
                or getattr(node.func, "attr", None) == "import_module"
            ):
                if node.args and isinstance(node.args[0], ast.Constant):
                    connect(key, node.args[0].value)
                elif key in producer | oracle:
                    raise ValueError("dynamic import " + key)

    def walk(seeds):
        seen = set()
        stack = list(seeds)
        while stack:
            n = stack.pop()
            if n not in seen:
                seen.add(n)
                stack.extend(edges[n])
        return seen

    left, right = walk(producer), walk(oracle)
    overlap = (left & right) - {"lab/strict.py", "lab/__init__.py", "verification/__init__.py"}
    require(not overlap, f"shared arithmetic: {overlap}")
    require(
        not any(p.startswith(("experiments/", "powersum/", "operations/")) for p in right),
        "oracle depends on production",
    )
    require(
        not any(
            p.startswith(("verification/", "operations/"))
            for p in walk({p for p in sources if p.startswith("powersum/")})
        ),
        "reverse dependency",
    )
    return dict(
        modules=len(sources),
        producer=len(left),
        oracle=len(right),
        edges=sum(map(len, edges.values())),
    )


def independence(r):
    values = {p: r.get(owner, p) for p, owner in r.owners.items() if p.endswith(".py")}
    roles = {
        name: {p for study in r.units.values() for p in study[name]}
        for name in ["producer", "oracle"]
    }
    return graph(values, **roles)


def unpack(raw):
    with gzip.open(io.BytesIO(raw), "rb") as f:
        data = f.read(128 * 1024**2 + 1)
    require(len(data) <= 128 * 1024**2, "gzip budget")
    return data


def compare(r: Registry):
    original = validate()
    results = {}

    def equal(sid, key):
        raw = r.get(sid, key)
        require(raw == original[key][2], key)
        return raw

    for sid in SERIES:
        prefix = f"datasets/{sid}/"
        if prefix + "manifest.json" not in r.files:
            continue
        manifest = load_json(equal(sid, prefix + "manifest.json"))
        for item in manifest.get("datasets", []):
            key = sid + "/" + item["id"]
            require(key not in results, key)
            body = unpack(equal(sid, prefix + item["path"]))
            alternate = unpack(equal(sid, prefix + item["csv"]))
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
            io.StringIO(equal("phase-5", "research/phase-5/proposition-catalogue.csv").decode())
        )
    )
    ids = [c["proposition_id"] for c in claims]
    require(len(set(ids)) == len(ids) == 56, "global propositions")
    for sid in SERIES[6:]:
        local = load_json(equal(sid, f"research/{sid}/result-registry.json"))
        ids.extend(n["id"] for n in local["nodes"] if re.fullmatch("R3-00[1-5]-P[0-9]{2}", n["id"]))
    require(len(set(ids)) == len(ids) == 87, "proposition inventory")
    for key in r.files.keys() & original.keys():
        if key.startswith(
            ("datasets/", "research/", "formal/", "verification/evidence/")
        ) and not key.endswith(".py"):
            equal(r.owners[key], key)
    return dict(datasets=results, primary_rows=280726, propositions=ids)


def replay_rows(r, sid, folder, projection):
    """Ordered, typed record equality. Keep work counts, limits, statuses and all witnesses."""
    import math

    prefix = f"datasets/{sid}/"
    old = load_json(r.get(sid, prefix + "manifest.json"))
    new = load_json((folder / "manifest.json").read_bytes())
    impl = next(k for k in ["implementation_sha", "source_sha"] if k in old)
    require(new[impl] == projection, "wrong generation revision")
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
    for a, b in zip(old["datasets"], new["datasets"], strict=True):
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
            if x == y and b"implementation_sha" not in x:
                continue
            left, right = normalize(load_json(x), old), normalize(load_json(y), new)
            if left != right or any(type(v) is not type(right[k]) for k, v in left.items()):
                raise ValueError((a["id"], n, [k for k in left if left[k] != right.get(k)]))
            # JSON distinguishes booleans from numbers, even in nested values.
            require(
                json.dumps(left, sort_keys=True) == json.dumps(right, sort_keys=True), (a["id"], n)
            )
        require(n == a["rows"], a["id"])
        total += n
    return total
