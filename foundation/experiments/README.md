# Experiment records

[再現環境](https://github.com/oz-coden/power-sum-equations/blob/main/guides/reproduction.md)を準備し、リポジトリ直下で実行する。

`manifest.schema.json` defines the version-1 record contract for future experiments. No cloud experiment or unknown-region exhaustive search has been run in Phase 0.

The schema checks structure, not mathematical truth. A semantic validator must additionally check bounds, term counts, defined handling of degree zero, nonzero-c normalization, SHA/input consistency, shard identity uniqueness and complete planned-shard coverage. In particular, a JSON Schema `uniqueItems` check cannot establish that different shard descriptions cover disjoint integer regions.

Store the immutable manifest and result hashes for every completed or interrupted experiment, including searches returning no solutions. See [the reproducibility policy](../docs/reproducibility-policy.md) before implementing a runner. The present schema is a design artifact, not a deployed experiment system.

## Phase 1 bounded comparisons

Run `python pslab.py experiment phase-1 --out build/counting` from the root. This is a 48-case complete reference comparison, not a high-performance solver. Actual solution sets, classifications, time/memory metadata and source hashes are saved in [datasets/phase-1](https://github.com/oz-coden/power-sum-equations/blob/main/studies/counting/data/README.md). Recheck with `python verification/check_phase1_artifacts.py`. The small comparison format is separate from the future distributed-search manifest; the latter still requires semantic coverage/restart validation before use.

## Phase 2 foundation examples

`python pslab.py experiment phase-2 --out build/maps` generates the versioned guarantee catalogue and narrow derivation/local-certificate examples. `python -m verification.check_phase2_artifacts` checks them independently. This is a theorem/examples dataset, not a performance benchmark. Optimized search comparisons, stage-separated costs, coverage and restart validation are Phase 3 work.
