# Power-Sum Equations — Version 2 infrastructure

This branch introduces a reusable, standard-library-only foundation for strict evidence parsing, content-addressed resources, versioned study manifests and historical V1 snapshot verification. It preserves the original [`README.md`](README.md) and the accepted V1 documentation byte-for-byte.

## Status

This is a reviewable intermediate increment, **not a completed 921-file migration or an independent audit**. No V1 mathematical source, data, proof or result was moved or changed. The previous R3-005 audit applies only to its historical snapshot and is not inherited as proof of the V2 implementation.

## Quick checks

Run these commands from the repository root:

```sh
python -m unittest verification.test_research_infrastructure -v
python -m powersum_research verify-lock
python -m powersum_research verify-snapshot
```

The commands can also be run from another working directory when passed explicit lock, manifest and repository paths. The lock binds file bytes; the established dataset manifests and independent checkers continue to establish typed records, coverage and mathematics.

## V2 documentation

- [Architecture and remaining migration work](docs/v2-architecture.md)
- [Study-authoring guide](docs/v2-study-guide.md)
- [921-file migration ledger](docs/v2-migration-ledger.csv)
- [Preservation and measurement report](docs/v2-migration-report.md)
- [Historical V1 identity and audit record](archives/v1-snapshot.json)
- [Resource-lock schema](schemas/resource-lock-v1.schema.json)
- [Study-manifest schema](schemas/study-v1.schema.json)

The baseline inventory binds commit `7e71cd513602f7ad62f08b4097acfd601d88c39f`, tree `0c41ab98e2c42d5dbe231594c34689240341f963`, 921 file blobs and their SHA-256 digests. It records proposed per-file dispositions and explicitly marks migration as incomplete. The dataset lock covers all 252 tracked files under `datasets/`.

The historical reports identify 64 primary datasets and 280,726 primary rows after R3-005. CSV and JSONL paired representations are not double-counted. General monotonicity and discrete concavity remain unresolved.
