# Experiment records

`manifest.schema.json` defines the version-1 record contract for future experiments. No cloud experiment or unknown-region exhaustive search has been run in Phase 0.

The schema checks structure, not mathematical truth. A semantic validator must additionally check bounds, term counts, defined handling of degree zero, nonzero-c normalization, SHA/input consistency, shard identity uniqueness and complete planned-shard coverage. In particular, a JSON Schema `uniqueItems` check cannot establish that different shard descriptions cover disjoint integer regions.

Store the immutable manifest and result hashes for every completed or interrupted experiment, including searches returning no solutions. See [the reproducibility policy](../docs/reproducibility-policy.md) before implementing a runner. The present schema is a design artifact, not a deployed experiment system.
