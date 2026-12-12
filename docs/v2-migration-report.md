# V2 migration and preservation report

## Scope of this increment

The historical baseline is the requested V1 commit `7e71cd513602f7ad62f08b4097acfd601d88c39f` and tree `0c41ab98e2c42d5dbe231594c34689240341f963`. The Git objects are present and the current branch began at that commit. No V1 mathematical library, study, dataset, checker, viewer, proof, accepted result, or historical evidence was moved or edited in this increment.

The reproducible ledger [`v2-migration-ledger.csv`](v2-migration-ledger.csv) contains one row for each of the 921 tracked baseline files. Each row has its path, Git blob object ID, byte-level SHA-256, byte length, broad asset category, proposed disposition from the requested classification vocabulary, and a status explicitly marking per-file migration incomplete. Proposed dispositions are deterministic directory-level triage; they are not a claim that the file has been migrated, reimplemented or individually semantically audited.

The baseline historical audit is referenced but not inherited as an audit of V2. See [`v1-snapshot.json`](../archives/v1-snapshot.json) for the commit, tree, audit reference and ledger digest.

The ledger's broad proposed dispositions are 367 historical-retention, 327 migration, 147 split/merge, 31 reimplementation, 27 relocation and 22 commonization. These are deterministic path/category triage counts; none is a per-file subject-matter sign-off. No asset was automatically deleted, deduplicated or regenerated.

## Data preservation

- Baseline tracked tree: 921 files; 39,307,668 bytes (working-tree size sum).
- `datasets/`: 252 tracked files, all included in `resources.lock.json` with a content digest and repository-relative locator.
- Historical research records report 64 primary datasets and 280,726 primary rows after the R3-005 additions. CSV and JSONL files are paired encodings and must not be summed as separate datasets.
- A raw scan of every `*.csv.gz` under `datasets/` finds 82 compressed CSV files and 291,792 data rows. This broader number includes auxiliary/derived data outside the 64-primary-dataset count; catalog semantics, not extension counts, define primary rows. Existing manifests/checkers remain authoritative for that distinction.
- CSV/JSONL compressed bytes and every other `datasets/` file remain unchanged from V1 in this branch; the lock binds current bytes, and the ledger separately binds V1 blob IDs and SHA-256 values.

These are byte-integrity and inventory statements. They do not constitute a fresh semantic replay of 64 datasets, proof equivalence for all mathematics, or independent audit.

## Mathematical preservation

The current change adds only a separate infrastructure package, new V2-specific documentation (`README-v2.md` and files under `docs/`), a lockfile, a migration inventory, tests and a generic CI workflow. Existing V1 README and verification guide remain byte-identical to preserve the historical guarantees. Since existing mathematical sources and study assets are untouched, this increment makes no mathematical corrections or status changes. Definitions, assumptions, domains, solution sets, exact figures, proof dependencies, counterexamples, citations and unresolved claims remain in V1. In particular, general monotonicity and discrete concavity remain unresolved.

No old PASS is treated as proof of a new implementation. The new strict parser, lock resolver and study validator are tested independently of the old mathematics; no generator/oracle convergence is introduced. Full before/after mathematical equivalence remains pending because full migration was not performed.

## Measured changes and checks

| Measurement | Result |
|---|---:|
| Baseline tracked files / tracked bytes | 921 / 39,307,668 |
| New V2 files (including ledger, reports, lock and tests) | 19 |
| Current file count after the additive V2 increment | 940 |
| Baseline dataset files locked | 252 |
| Primary datasets / primary rows (historical research reports) | 64 / 280,726 |
| All compressed CSV files / rows (broader raw scan) | 82 / 291,792 |
| New focused V2 tests | 10 tests |
| Python runtime in this work environment | 3.14.2 |
| External runtime dependencies added | 0 |
| New package modules / internal import edges / cycles | 7 / 12 / 0 |
| New package imports of legacy math (`powersum`) | 0 |

The new tests exercise duplicate JSON keys, escaped keys, NaN/infinities/overflow, strict UTF-8 and Unicode escapes, exact integers beyond 4,300 decimal digits, JSONL structure, CSV header/width/canonical integers, ZIP member constraints and limits, byte-hash rebinding, exact dependency digest/cycles, study references, published schema parsing, resource caps and parser recovery.

The package-aware complete test discovery ran 228 tests successfully. The R3-005 saved-evidence check, 58 semantic-rebinding rejection cases, 434 positive export points, and the 822-file historical preservation guard also passed. The Python wheel built and ran from an isolated install outside the checkout without adding runtime dependencies. On this environment the new workflow's local checks took 0.26 s for 10 tests, 0.43 s for the 252-resource / 21,155,441-byte lock, and 5.77 s for V1 snapshot/ledger replay (about 6.46 s total; excludes runner setup and network). The generic GitHub Actions workflow is configured but its remote run remains pending. No independent V2 audit was run as part of this work.

No legacy algorithm was relocated or deduplicated, so a V1 duplicate-code reduction cannot be claimed or measured from this additive increment. The seven-module V2 infrastructure import graph was measured separately as acyclic and independent of the legacy mathematical package.

## Residual work

Complete V2 migration, row-level semantic comparison, independent arithmetic replay after any code movement, experiment execution/resource scheduling, restart and coverage contracts, schema publication, CI dependency routing, formal proof migration, independent V2 audit and formal archival/acceptance remain outstanding. This report must not be read as a completion certificate.
