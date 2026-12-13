# Phase 3 bounded analytical datasets

The [manifest](manifest.json) binds the specification, implementation revision, source hashes, row counts and decompressed JSONL hashes. CSV and JSONL are stored as deterministic gzip files. [Data dictionary and exact scopes](../../research/phase-3/data-dictionary.md); [interactive viewer](../../analysis/README.md).

```sh
python experiments/phase3_data.py --timings
python verification/check_phase3_data.py
python analysis/serve.py
```

Generate from committed inputs when publishing. Each run changes timing/provenance fields; exact mathematical data are independently replayed. These are explicitly finite supports and matched small-box searches, not unknown-region record searches or infinite-domain nonexistence proofs. Decimal integer strings must remain exact when imported. Do not load large constants as IEEE floating-point values.

All 13 datasets comprise 16,921 rows. The compressed checked-in data remain below 1 MB. Larger future raw datasets require a separate storage, version and retention plan. Known guarantees from the Phase 2 map retain their original Subjects and meanings.
