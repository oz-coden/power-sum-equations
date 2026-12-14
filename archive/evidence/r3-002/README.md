# R3-002 verification evidence

[Manifest](manifest.json) binds committed validation HEAD `bb2e117b407fc7508fbe495e140fd58c436c84ad`, its tree, 22 mathematical/implementation sources, 12 data artifacts and four saved evidence artifacts. These are implementation-owner checks, not independent audit.

- `self-verification.json.gz`: all55 stages, including retained50, Python174 tests, JavaScript166 groups, Lean24 auxiliaries and Z3 three models.
- `browser.json.gz`: real loopback HTTP and pinned Chromium, ten views/620 exported rows,12 hash-rebound semantic rejections, failure clearing, direct-save prevention, recovery, initial barrier and stale-response rejection.
- `browser-exports.zip`: the unaltered CSV/JSONL and observation exports for all ten views. The evidence checker compares every record with the mathematical datasets.
- [Sign-plane screenshot](sign-plane.png): actual6th powers modulo16, all66 saved sign splits.

Only transient local path prefixes in reports are replaced by explicit tokens. Original report hashes are retained; source identifiers and mathematical results are not relabelled. Final-head push/PR CI repeats all retained old views/42 R3-001 fixtures and the new validation. Final run links belong in PR #9, avoiding a self-referential commit SHA.

Run `python -m verification.check_r3_002_evidence` after restoring historical objects as described in the [research record](../../../studies/saturation/papers/README.md). Experiment generation limits and browser/CI costs are separate; no performance guarantee follows from one timed run.
