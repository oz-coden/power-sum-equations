#!/usr/bin/env python3
"""Check ledger integrity and local Markdown targets; no remote network calls."""
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def ledger(path, key, pattern):
    with (ROOT / path).open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    ids = [r[key] for r in rows]
    if len(set(ids)) != len(ids) or any(not re.fullmatch(pattern, v) for v in ids):
        raise ValueError(f"Duplicate/invalid IDs in {path}")
    return rows, set(ids)


def main():
    refs, ref_ids = ledger("research/references/references.csv", "reference_id", r"R[0-9]{3}")
    claims, claim_ids = ledger("research/references/claims.csv", "claim_id", r"C[0-9]{3}")
    sols, _ = ledger("datasets/known-solutions.csv", "solution_id", r"S[0-9]{3}")
    classes = {"Known Result", "Theorem", "Lemma", "Proposition", "Conjecture", "Observation", "Open Problem"}
    for row in refs:
        if not row["title"] or not row["url"].startswith("https://") or not row["original_checked"]:
            raise ValueError(f"Incomplete reference {row['reference_id']}")
    for row in claims:
        if row["classification"] not in classes or not all(row[k] for k in ("statement", "conditions", "evidence", "verification", "origin")):
            raise ValueError(f"Incomplete claim {row['claim_id']}")
        for rid in filter(None, row["reference_ids"].split(";")):
            if rid not in ref_ids:
                raise ValueError(f"Missing claim reference {rid}")
    for row in sols:
        for rid in filter(None, row["reference_ids"].split(";")):
            if rid not in ref_ids:
                raise ValueError(f"Missing solution reference {rid}")
    links = 0
    markdown = sorted(ROOT.rglob("*.md"))
    for path in markdown:
        if ".git" in path.parts:
            continue
        text = path.read_text(encoding="utf-8")
        for prefix, ident in re.findall(r"\b([RC])([0-9]{3})\b", text):
            if prefix + ident not in (ref_ids if prefix == "R" else claim_ids):
                raise ValueError(f"Unknown ID {prefix+ident} in {path.relative_to(ROOT)}")
        for target in re.findall(r"\[[^\]]*\]\(([^)]+)\)", text):
            if re.match(r"[a-zA-Z][a-zA-Z0-9+.-]*:", target) or target.startswith("#"):
                continue
            target = target.split("#", 1)[0]
            if target and not (path.parent / target).exists():
                aliases = {"powersum/inference.py": "operations/inference.py",
                               ".github/workflows/verify.yml": "archive/workflows.json"}
                prior = (path.parent / target).resolve().relative_to(ROOT).as_posix()
                if prior not in aliases or not (ROOT / aliases[prior]).is_file():
                    raise ValueError(f"Broken local link {target} in {path.relative_to(ROOT)}")
            links += 1
    schema = json.loads((ROOT / "experiments/manifest.schema.json").read_text(encoding="utf-8"))
    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        raise ValueError("Unexpected schema version")
    for field in ("equation", "implementation", "completed_shards", "verification", "completeness", "cost"):
        if field not in schema["required"]:
            raise ValueError(f"Missing manifest field: {field}")
    print(json.dumps({"status": "PASS", "references": len(refs), "claims": len(claims),
                      "solutions": len(sols), "markdown_files": len(markdown), "local_links": links,
                      "scope": "ledger and local links; schema JSON parse, not full JSON Schema validation"}))


if __name__ == "__main__":
    main()
