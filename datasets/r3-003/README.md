# R3-003 exact local additive profiles

Two primary datasets, 3,677 rows: 1,134 exact-image families and 2,543 fixed-degree CRT comparisons. CSV and JSONL gzip encode the same records. `family-summary.csv` is a derived projection, not another primary experiment.

See [data dictionary](../../research/r3-003/data-guide.md), [fixed plan](../../research/r3-003/plan.json), [observations](../../research/r3-003/README.md) and [ordinary proofs](../../research/r3-003/mathematics.md). The generator/checker source is `ca17fc02bd92ac74aa0058932ae122556ee9f6ee`; source blobs and input hash are bound in manifest.json. It preserves the general Subject degree cap64: larger exponents here belong only to the dedicated finite residue experiment.

Regenerate from the source commit into a new directory using `python experiments/r3_003.py --output /tmp/r3-003-reproduction`. Existing output is never overwritten. Calibration, production and independent checking share a60-second deadline and each worker has512MiB virtual address space. The successful run took21.372s and saved1,730,095 bytes before derived human-readable additions. A failed CSV-field-limit attempt is retained separately; both attempts total29.908s. No unknown global integer search or cloud resource is involved.

Integers encoding sets are hexadecimal strings. Read with arbitrary-precision `int(value,16)`; do not cast to floating point. Original mathematical data remains unchanged, including all historical unresolved labels. This new result refutes a universal gap conjecture; it does not resolve the other sign-optimality conjectures or assert global integer solvability.
