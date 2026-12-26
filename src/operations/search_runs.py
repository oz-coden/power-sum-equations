"""Deterministic first-coordinate shards and atomically committed checkpoints.

A partial shard is discarded and retried. Only whole independently replayed
shards become durable. This is a bounded prototype, not a large-search proof.
"""

import hashlib, json, os, re, tempfile, time
from pathlib import Path
from itertools import product
from lab.strict import load_json
from powersum.search import solve, validate, Limits, validate_options
from powersum.v2 import Subject, integer
from verification.search_checker import check, intervals


def digest(value):
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    ).hexdigest()


def shards(subject, width=2):
    integer(width, "shard width", 1)
    bounds, total = validate(subject)
    if not bounds:
        return [{"id": "S0000", "bounds": []}]
    lo, hi = bounds[0]
    out = []
    for a in range(lo, hi + 1, width):
        out.append(
            {
                "id": f"S{len(out):04d}",
                "bounds": [[a, min(hi, a + width - 1)], *[list(b) for b in bounds[1:]]],
            }
        )
    return out


def check_coverage(subject, parts):
    """Independent interval sweep, then actual candidate-set replay in small boxes."""
    s = subject.to_dict()
    n = subject.equation.k
    full, _ = validate(subject)
    if len({p["id"] for p in parts}) != len(parts):
        raise ValueError("Duplicate shard ID")
    if n == 0:
        if len(parts) != 1 or parts[0]["bounds"] != []:
            raise ValueError("Empty tuple coverage")
    else:
        cursor = full[0][0]
        for p in sorted(parts, key=lambda x: x["bounds"][0][0]):
            intervals(s, p["bounds"])
            b = p["bounds"]
            if b[1:] != [list(z) for z in full[1:]] or b[0][0] != cursor or b[0][1] < b[0][0]:
                raise ValueError("Gap/overlap/noncanonical partition")
            cursor = b[0][1] + 1
        if cursor != full[0][1] + 1:
            raise ValueError("Missing endpoint")
    total = validate(subject)[1]
    if total <= 20_000:
        all_points = set(product(*intervals(s, [list(b) for b in full])))
        seen = set()
        for p in parts:
            pts = set(product(*intervals(s, p["bounds"])))
            if seen & pts:
                raise ValueError("Overlapping candidate sets")
            seen |= pts
        if seen != all_points:
            raise ValueError("Incomplete candidate union")
    return {
        "valid": True,
        "candidate_total": str(total),
        "partition": "first-coordinate closed intervals",
        "actual_set_replay": total <= 20_000,
    }


def atomic_write(path, value, before_replace=None):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w") as f:
            json.dump(value, f, sort_keys=True, ensure_ascii=False)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        if before_replace:
            before_replace()
        os.replace(name, path)
        # Best-effort directory durability on supported POSIX filesystems.
        dirfd = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(dirfd)
        finally:
            os.close(dirfd)
    finally:
        if os.path.exists(name):
            os.unlink(name)


def run(
    subject,
    path,
    *,
    implementation_sha,
    input_hashes,
    algorithm="modular_dfs",
    width=2,
    moduli=(7, 8, 9),
    limits=None,
    stop_after=None,
    cancel=None,
    provenance=None,
):
    limits = Limits() if limits is None else limits
    if type(limits) is not Limits:
        raise ValueError("Limits type")
    limits.validate()
    validate_options(algorithm, "all", moduli)
    if (
        type(input_hashes) is not dict
        or not input_hashes
        or any(
            type(k) is not str or type(v) is not str or not re.fullmatch("[0-9a-f]{64}", v)
            for k, v in input_hashes.items()
        )
    ):
        raise ValueError("Input hashes required")
    # API callers may pin a Git commit. The CLI pins the complete source digest.
    sources = {k: v for k, v in input_hashes.items() if k != "subject"}
    if type(implementation_sha) is not str or not (
        re.fullmatch("[0-9a-f]{40}", implementation_sha)
        or (sources and implementation_sha == digest(sources))
    ):
        raise ValueError("Implementation SHA required")
    if stop_after is not None:
        integer(stop_after, "stop after complete shards", 0)
    parts = shards(subject, width)
    coverage = check_coverage(subject, parts)
    config = {
        "schema_version": "3",
        "subject": subject.to_dict(),
        "parts": parts,
        "algorithm": algorithm,
        "moduli": list(moduli),
        "limits": {
            "work": limits.work,
            "seconds": limits.seconds,
            "entries": limits.entries,
        },
        "implementation_sha": implementation_sha,
        "input_hashes": input_hashes,
    }
    key = digest(config)
    path = Path(path)
    saved = []
    save_seconds = 0.0
    origin = provenance

    def verify_shard(r, part):
        check(r, config["subject"], part["bounds"])
        if not r["complete"] or r["mode"] != "all":
            raise ValueError("Incomplete enumeration shard")
        for field in ("algorithm", "limits", "moduli"):
            if digest(r[field]) != digest(config[field]):
                raise ValueError(f"Checkpoint shard mismatch: {field}")

    if path.exists():
        payload = path.read_bytes()
        old = load_json(payload, require_object=True, max_bytes=len(payload))
        if digest(old.get("config")) != key or old.get("binding") != key:
            raise ValueError("Checkpoint version/input/Subject mismatch")
        if old.get("payload_hash") != digest(old.get("completed")):
            raise ValueError("Checkpoint corruption")
        saved = old["completed"]
        if type(saved) is not list or len(saved) > len(parts):
            raise ValueError("Completed prefix")
        for p, r in zip(parts, saved):
            verify_shard(r, p)
        origin = old.get("origin", provenance)

    def save(reason):
        nonlocal save_seconds
        t = time.perf_counter()
        out = {
            "config": config,
            "binding": key,
            "completed": saved,
            "payload_hash": digest(saved),
            "complete": len(saved) == len(parts),
            "stop_reason": reason,
            "coverage": coverage,
        }
        if provenance is not None:
            out.update(origin=origin, provenance=provenance)
        atomic_write(path, out)
        save_seconds += time.perf_counter() - t
        return out

    new = 0
    reason = "complete"
    try:
        for p in parts[len(saved) :]:
            if stop_after is not None and new >= stop_after:
                reason = "user_interrupt"
                break
            r = solve(
                subject,
                algorithm,
                bounds=p["bounds"],
                moduli=moduli,
                limits=limits,
                cancel=cancel,
            )
            if not r["complete"]:
                reason = r["stop_reason"]
                break
            verify_shard(r, p)
            saved.append(r)
            new += 1
            save("checkpoint")
    except KeyboardInterrupt:
        reason = "user_interrupt"
    except Exception:
        save("exception")
        raise
    out = save(reason)
    out["checkpoint_seconds"] = save_seconds
    return out
