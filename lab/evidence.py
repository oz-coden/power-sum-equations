"""Validate command-specific evidence independently of the receipt inventory."""

import csv
import gzip
import io
import re
import zipfile

from . import calibration, observations, transfers
from .core import ROOT, SERIES, digest, equal, measured, require
from .registry import read, sha
from .strict import load_json, load_jsonl, read_zip_members

PROFILES = read(ROOT / "registry/observations.json")


def auxiliary(path, established):
    raw = path.read_bytes()
    if path.suffix == ".gz":
        with gzip.open(path, "rb") as f:
            raw = f.read(128 * 1024**2 + 1)
        require(len(raw) <= 128 * 1024**2, "compressed evidence")
        path = path.with_suffix("")
    ext = path.suffix
    if ext == ".json":
        doc = load_json(raw, require_object=True)
        if not established:
            require(
                ("ok" in doc or "status" in doc)
                and doc.get("ok", True) is True
                and doc.get("status", "PASS") == "PASS",
                path.name,
            )
        return doc
    if ext == ".jsonl":
        load_jsonl(raw)
    elif ext == ".csv":
        rows = csv.reader(io.StringIO(raw.decode(), newline=""), strict=True)
        header = next(rows, [])
        require(
            header
            and len(set(header)) == len(header)
            and all(len(row) == len(header) for row in rows),
            "CSV shape",
        )
    elif ext == ".png":
        require(raw.startswith(b"\x89PNG\r\n\x1a\n") and raw.endswith(b"IEND\xaeB`\x82"), "PNG")
    elif ext == ".zip":
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            members = z.namelist()
        require(members, "empty archive")
        read_zip_members(raw, expected_members=members)
    else:
        require(
            ext in {".log", ".txt", ".md"} and raw.decode().strip(),
            "empty or unsupported auxiliary evidence",
        )
    return None


def structured_log(path, schema, node):
    raw = path.read_bytes()
    if "tests" in schema:
        cases = re.findall(r"(?m)^(test_.*) \.\.\. ok$", raw.decode())
        require(digest("\n".join(cases).encode()) == schema["cases"], "test identity")
        schema = schema["tests"]
        text = raw.decode().rstrip()
        require(
            re.search(rf"(?m)^Ran {schema} tests? in ", text) and text.endswith("\nOK"),
            "unittest summary",
        )
        return {}
    if schema.get("jsonl"):
        return {"examples": load_jsonl(raw)}
    if node:
        raw = re.sub(
            rb"(?m)^\(node:\d+\) \[UNDICI-EHPA\] Warning: [^\n]*\n\(Use .node --trace-warnings [^\n]*\n?",
            b"",
            raw,
        )
    result = load_json(raw, require_object=True)
    require(result.get("status", "PASS") == "PASS", "failed command " + path.name)
    return result


def compare_report(report, log):
    require(report.get("status") == "PASS" and not report.get("page_errors"), "report failure")
    summary = dict(report)
    if "presets" in report:
        summary["views"] = len(report["presets"])
        summary["rows"] = report.get("exported_rows")
        if "wall_seconds" in report:
            summary["seconds"] = report["wall_seconds"]
            summary["exported_rows"] = sum(p["export_rows"] for p in report["presets"])
    if "mutations" in report:
        summary["semantic_mutations"] = summary["rejected_mutations"] = len(report["mutations"])
    if "raw_cases" in report:
        summary["raw_count"] = len(report["raw_cases"])
    for key, value in log.items():
        target = summary[key]
        if isinstance(target, list) and type(value) is int:
            target = len(target)
        equal(value, target, "log/report " + key)


def observe(folder, definition, group, sid, index, projection, step):
    seconds = step["seconds"]
    key = f"{group}/{sid}/{index}"
    known = sid in SERIES
    records = {}
    docs = {}
    log = {}
    if known:
        profile = PROFILES[key]
        schema = profile.get("log", {})
        log = structured_log(
            folder / definition.log,
            schema,
            definition.command[0] == "node",
        )
        observations.clocks(log, seconds)
        observations.process_metrics(log, step)
        if group == "check":
            observations.checker_limits(definition.command, log)
        if "tests" in schema:
            observations.test_duration((folder / definition.log).read_text(), seconds)
        for field in ("checked_sha", "head_sha", "implementation_commit", "implementation_sha"):
            if field in log:
                equal(log[field], projection, "log projection " + field)
        if "selected_input_sha256" in log:
            from .registry import Registry

            registry = Registry()
            selected = log["selected_input_sha256"]
            equal(selected, {k: digest(registry.get(sid, k)) for k in selected}, "selected inputs")
    for name in sorted(definition.evidence):
        path = folder / name
        doc = auxiliary(path, known)
        if known and path.suffix in {".csv", ".jsonl", ".gz"}:
            docs[name] = digest(
                gzip.decompress(path.read_bytes()) if path.suffix == ".gz" else path.read_bytes()
            )
        if known and doc is not None:
            docs[name] = doc
            if name.endswith(("inputs/report.json", "m01/report.json")):
                bundle = (
                    "rebound.zip" if name.endswith("inputs/report.json") else "fixture-payloads.zip"
                )
                docs[name] = observations.fixtures(doc, path.with_name(bundle))
            if path.name in {"browser-report.json", "report.json"}:
                compare_report(doc, log)
                observations.clocks(doc, seconds)
                if "normal_loads" in doc:
                    calibration.contains(seconds, *(x["seconds"] for x in doc["normal_loads"]))
                if profile.get("wall_limit") is not None:
                    require(doc["wall_seconds"] < profile["wall_limit"], "browser budget")
                if "head_sha" in doc:
                    require(doc["head_sha"] == projection, "report projection")
            elif name == "restart.json":
                require(
                    doc["status"] == "PASS"
                    and doc["coverage"]["valid"] is True
                    and doc["implementation_sha"] == projection,
                    "restart",
                )
                observations.restart_clocks(doc, seconds)
                equal(
                    log,
                    dict(
                        status="PASS",
                        complete=doc["observations"][-1]["complete"],
                        resumes=len(doc["observations"]),
                    ),
                    "restart summary",
                )
        records[name] = digest(path.read_bytes())
    if known and not (group == "experiment" and sid in calibration.GATES):
        # R3 execution logs are compared in full against the validated products.
        if profile.get("boundary"):
            finite = read(folder / "product/finite-verification.json")
            equal(log["measurements"], finite["measurements"], "R4 measurements")
            equal(
                log.pop("bytes"),
                sum(f.stat().st_size for f in (folder / "product").iterdir()),
                "R4 bytes",
            )
        if definition.preserve:
            initial = read(folder / "handoff/manifest.json")
            equal(log, {k: initial[k] for k in log}, "initial tables")
            log.pop("output_bytes")
        if profile.get("inventory"):
            manifest = read(folder / "product/manifest.json")
            equal(
                log["datasets"],
                [[row["id"], row["rows"]] for row in manifest["datasets"]],
                "datasets",
            )
        if profile.get("transfers"):
            transfers.response_files(folder, docs)
        expected = profile["signature"]
        equal(observations.signature(log, docs), expected, "fixed observations " + key)
    return records


def validate_steps(folder, receipt, definitions, group, sid, limit):
    """Check the actual transfer sequence, including stdout and non-producing roles."""
    transfer = {}
    projection = receipt["projection"]
    for i, (step, d) in enumerate(zip(receipt["steps"], definitions, strict=True)):
        require(
            step["role"] == d.role and step["command"] == d.command and step["log"] == d.log,
            "command role",
        )
        require(
            step["run_id"] == receipt["run_id"]
            and step["log_sha256"] == digest((folder / d.log).read_bytes()),
            "log identity",
        )
        require(step["received"] == sha(transfer), "handoff")
        emitted = step["emitted"]
        require(set(emitted) == (set(d.outputs) if not d.stdout else {d.stdout}), "stage outputs")
        require(all(re.fullmatch("[0-9a-f]{64}", v) for v in emitted.values()), "output digest")
        if d.stdout:
            require(emitted[d.stdout] == step["log_sha256"], "stdout binding")
        transfer.update(emitted)
        equal(
            step["evidence"],
            observe(folder, d, group, sid, i, projection, step),
            "step evidence",
        )
        if group == "experiment" and sid in calibration.GATES:
            report = read(folder / "product/execution.json")
            calibration.contains(
                step["seconds"], report.get("joint_seconds", report.get("joint_wall_seconds"))
            )
            for worker in report.get("measurements", report.get("steps")):
                result = worker["result"]
                observations.process_metrics(result.get("generation", result), step)
        for key, bound in (
            ("cpu", limit.cpu),
            ("seconds", limit.seconds),
            ("rss_bytes", limit.rss),
        ):
            require(measured(step[key]) <= bound, "exceeded " + key)
        require(type(step["rss_bytes"]) is int, "RSS")
    return transfer


def added(folder, previous, d):
    from .execution import files

    current = files(folder)
    require(previous.items() <= current.items(), "modified earlier evidence")
    require(current.keys() - previous.keys() == {d.log, *d.evidence}, "command evidence set")
    return {name: current[name] for name in d.evidence}


def validate_run(folder, z, defs, group, sid, budget, plan=None):
    from .contract import required_files
    from .execution import artifacts, sidecar

    for field in ("python", "platform"):
        observations.runtime(field, z[field])
    need = required_files(defs, plan if group == "experiment" else None)
    if group == "check" and plan["method"] == "oracle":
        need.update("check-product/" + k for k in plan["files"])
    require(defs and set(artifacts(folder)) - {"binding.json"} == need, "evidence set")
    for d, s in zip(defs, z["steps"], strict=True):
        require(
            set(s)
            == set(
                "role log run_id received emitted evidence command seconds cpu rss_bytes log_sha256 exit_code".split()
            )
            and type(s["exit_code"]) is int
            and s["exit_code"] == 0,
            "step record",
        )
        equal(read(folder / (d.log + ".json")), sidecar(z, s), "step receipt")
    transfer = validate_steps(folder, z, defs, group, sid, budget)
    if group == "experiment":
        equal(
            transfer,
            {plan["root"] + "/" + k: v for k, v in z["validation"]["files"].items()},
            "product transfer",
        )
        if sid in SERIES:
            for name in (
                "execution.json",
                "manifest.json",
                "finite-verification.json",
                "metadata.json",
                "comparison.json",
            ):
                file = folder / "product" / name
                if file.is_file():
                    doc = read(file)
                    env = doc.get("environment", doc)
                    for field in ("python", "platform"):
                        if field in env:
                            equal(env[field], z[field], "runtime " + field)
        if sid == "phase-1":
            observations.comparison_clocks(
                read(folder / "product/comparison.json"), z["steps"][0]["seconds"], z["steps"][0]
            )
        if sid == "phase-3":
            observations.table_clocks(
                folder / "product", sid, z["steps"][0]["seconds"], z["steps"][0]
            )
        if sid == "phase-4":
            first = read(folder / "handoff/manifest.json")
            final = read(folder / "product/manifest.json")
            extension = final["research_stage"]["wall_seconds"]
            require(first["wall_seconds"] <= 180 and extension <= 180, "Phase 4 deadline")
            observations.table_clocks(folder / "product", sid, extension, z["steps"][1])
            require(
                digest((folder / "handoff/manifest.json").read_bytes())
                == z["steps"][0]["emitted"]["generated/manifest.json"],
                "intermediate manifest",
            )
            equal(
                read(folder / "00.log"),
                {k: first[k] for k in read(folder / "00.log")},
                "base report",
            )
            equal(
                read(folder / "01.log"),
                dict(
                    total_rows=final["total_rows"],
                    datasets=len(final["datasets"]),
                    stage=final["research_stage"],
                ),
                "extension report",
            )
            previous = {
                k: v
                for k, v in final.items()
                if k not in {"total_compressed_data_bytes", "research_stage"}
            }
            previous["datasets"] = final["datasets"][: len(first["datasets"])]
            previous["total_rows"] = sum(t["rows"] for t in previous["datasets"])
            equal(first, previous, "intermediate tables")
        if sid == "phase-2":
            meta = read(folder / "product/metadata.json")
            equal(
                read(folder / "00.log"), {k: meta[k] for k in read(folder / "00.log")}, "map report"
            )
    elif group == "check" and plan["method"] == "oracle":
        equal(
            {key: digest((folder / "check-product" / key).read_bytes()) for key in plan["files"]},
            {k: transfer["generated/" + k] for k in plan["files"]},
            "check bytes",
        )
        equal(
            read(folder / defs[-1].log),
            {k: transfer["generated/" + k] for k in plan["files"]},
            "oracle target",
        )
