# Version 2 research infrastructure

## Status and migration boundary

This branch introduces a reusable, standard-library-only infrastructure layer. It does **not** claim to have migrated all 921 V1 files or revalidated every mathematical result. Existing mathematics, formal proofs, datasets, analysis pages, and research-specific verification remain in their original locations and are not edited by this infrastructure change. The V1 commit and tree are recorded in [`archives/v1-snapshot.json`](../archives/v1-snapshot.json); its full file inventory and proposed dispositions are in [`v2-migration-ledger.csv`](v2-migration-ledger.csv).

V1 remains the accepted historical snapshot. A previous audit applies to that snapshot only; it is not inherited as proof of this new code. The new parser, lock, and study-manifest paths have their own focused regressions.

## Layers

| Layer | Responsibility | Target dependency rule |
|---|---|---|
| `powersum/` | Existing mathematical APIs and generators | Must not depend on research I/O, manifests, or evidence |
| `verification/` | Existing independent arithmetic oracles, regression and evidence checks | May read mathematical outputs; it must not import generator implementations for arithmetic replay |
| `powersum_research/strict.py` | Strict byte/JSON/JSONL/CSV/ZIP parsing, exact integers, bounded input sizes | Standard library only; contains no equation mathematics |
| `powersum_research/resources.py` | Versioned IDs, content digests, lock validation, dependency graph and resolver | Resolves bytes; does not interpret mathematical claims |
| `powersum_research/studies.py` | Study lifecycle and claim metadata; exact resource references | Validates references against a lock; does not prove a claim |
| `experiments/`, `analysis/`, `formal/` | Existing research runners, viewers and Lean components | Preserved as V1-era assets pending staged migration |

This arrangement shares I/O and provenance code without sharing the generator's mathematical implementation with the independent oracle. The new package never imports `powersum`. The table states the target boundary, not a claim that every legacy module already complies: for example, the V1 `powersum` CLI retains a legacy import from `verification`. That reverse dependency must be removed in a reviewed migration step; this PR does not alter it or assert complete dependency separation.

## Identity, storage and reproducibility

Every locked asset has a stable `resource_id`, semantic `version`, `schema_id`, `sha256` of the exact stored bytes, a relative `locator`, and explicitly pinned dependency triples (`resource_id`, version, digest). The study manifest references resource identities and digests, never another study's directory. The locator is resolved from the lockfile's directory, is constrained below that root, and is verified before use. Moving the lockfile and its resource tree together therefore preserves resolution regardless of the process working directory.

`resources.lock.json` locks all 252 tracked files under `datasets/`. It freezes file bytes, not mathematical meaning. For compressed data the lock hashes the compressed bytes; existing dataset manifests and checkers remain responsible for decompressed records, schema meaning, row coverage and mathematics. A resource lock is not a signature and is not an independent audit.

Use explicit paths in formal/reproducible runs. Library consumers should use `ResourceResolver.read_bytes()` to consume the same verified bytes rather than reopening a resolved path:

```sh
python -m powersum_research verify-lock --lock /absolute/path/to/resources.lock.json
python -m powersum_research verify-study \
  --manifest /absolute/path/to/studies/example/study.json \
  --lock /absolute/path/to/resources.lock.json
```

No command requires the caller's current directory to be the repository root. Size limits, exact member inventories, file type and content digests are checked before resources are accepted. Path escape, symlinks, missing files, duplicate identities, missing/mismatched dependencies and dependency cycles fail closed.

## Strict evidence boundary

The versioned parser contract rejects duplicate JSON keys (including equivalent escaped keys), non-standard and overflowed non-finite numbers, invalid UTF-8, unpaired escaped surrogates, malformed JSONL, unexpected JSONL blank records, CSV header/width/type deviations, and duplicate/unknown/missing/unsafe ZIP members. Integers remain exact beyond the runtime's default decimal-string conversion limit, subject to a one-million-digit parser cap and the byte limits. CSV integer fields use canonical base-10 spelling. Default byte, row, record, archive-member, compressed-size and uncompressed-size caps bound input processing.

Canonical JSON uses sorted keys, compact separators, ASCII escapes and one final newline. This is a deterministic serialization helper, not a JSON Canonicalization Scheme implementation and not an assertion that two different input encodings have the same mathematical meaning.

## Study lifecycle and claim status

A study manifest is versioned independently from resource versions. It records a study ID, lifecycle status (`exploratory`, `formal`, or `archived`), explicit scope, pinned resource references, and claims with assumptions and status (`proven`, `conjecture`, `refuted`, `open`, or `observed`). The validator prevents dangling or rebound resource references and invalid status labels; it cannot judge whether a theorem is true or whether an observation supports a claim.

The structural contracts are published in [`schemas/resource-lock-v1.schema.json`](../schemas/resource-lock-v1.schema.json) and [`schemas/study-v1.schema.json`](../schemas/study-v1.schema.json). The Python validators add semantic checks (duplicate keys and IDs, digest binding, dependency closure and cycles) that JSON Schema alone cannot express.

The preserved open conjectures, including general monotonicity and discrete concavity, remain open. No result or assumption was changed to fit the new schema.

## Historical snapshot and verification lifecycle

The V1 baseline is identified by:

- commit `7e71cd513602f7ad62f08b4097acfd601d88c39f`;
- tree `0c41ab98e2c42d5dbe231594c34689240341f963`;
- the supplied final-audit record and a deterministic per-file Git blob + SHA-256 ledger.

The commit/tree and ledger provide a retrieval and verification path independent of tags. From a clone containing the commit, the original project can be extracted without changing the current checkout:

```sh
git archive 7e71cd513602f7ad62f08b4097acfd601d88c39f | tar -x -C /path/to/empty/destination
python -m powersum_research verify-snapshot
```

`verify-snapshot` verifies the baseline Git tree, every file's generated ledger row, the ledger digest and its file/byte totals. The historical reproduction instructions in the V1 [`verification/README.md`](../verification/README.md) remain the instructions for that exact tree.

Exploratory runs, formal runs, normal PR checks, study-dependent regression, full regression, historical reproduction, independent review and formal acceptance are distinct lifecycle stages. This increment adds one reusable, standard-library-only infrastructure workflow for strict-input tests, dataset locks and the V1 snapshot. It leaves audited historical workflow files unchanged and does not add one workflow per study. It does not replace existing independent arithmetic checks, browser runs, Lean checks or audit gates, and no existing guarantee has been removed for speed.

## Deliberately incomplete areas

The following work is required before describing the redesign as complete:

1. Move or wrap all 921 assets into study-oriented manifests and validate the disposition of every item with subject-matter review; the current ledger is a reproducible inventory and proposed classification, not a completed migration.
2. Port existing mathematical APIs and preserve independent implementations while comparing exact outputs, domain conventions, counterexamples and guarantee classes.
3. Add a general experiment runner with resource quotas, restart/shard coverage contracts, run manifests and evidence sealing; existing scripts still own their current execution semantics.
4. Introduce formal schemas and semantic validators for the study, run, evidence, data and archive manifests, with compatibility/versioning policy.
5. Link study dependency graphs to selective regression while retaining a safe full-regression path for shared/unclassified changes.
6. Reconcile all dataset catalogs and replay meaning-level checks after any future relocation or transformation.
7. Obtain an independent audit of V2 code and the complete migration. Author-side tests are not independent review.

This incremental architecture intentionally avoids moving the primary 280,726-row result set before those controls exist.
