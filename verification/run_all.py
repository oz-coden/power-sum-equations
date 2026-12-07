#!/usr/bin/env python3
"""Run the bounded Phase 0 checks and write a timestamped self-verification report."""
import argparse
import hashlib
import json
import platform
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "verification/latest-report.json")
    args = parser.parse_args()
    checks = []
    for filename in ("verify.py", "independent_check.py", "check_foundations.py", "check_definitions.py", "check_repository.py", "resource_estimates.py"):
        started = time.monotonic()
        completed = subprocess.run([sys.executable, str(ROOT / "verification" / filename)], cwd=ROOT, capture_output=True, text=True, check=True)
        checks.append({"script": filename, "wall_seconds": round(time.monotonic() - started, 6), "result": json.loads(completed.stdout)})
    paths = sorted([*ROOT.rglob("*.md"), *ROOT.rglob("*.csv"), *ROOT.rglob("*.py"), ROOT / "experiments/manifest.schema.json"])
    hashes = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
              for p in paths if ".git" not in p.parts}
    report = {"status": "PASS", "scope": "Phase 0 bounded self-verification; not independent audit or unknown-region search",
              "executed_at_utc": datetime.now(timezone.utc).isoformat(), "python": platform.python_version(),
              "platform": platform.platform(), "checks": checks, "input_sha256": hashes}
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "checks": len(checks), "hashed_inputs": len(hashes)}))


if __name__ == "__main__":
    main()
