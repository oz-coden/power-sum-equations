# exact local additive profiles

Two primary datasets, 3,677 rows: 1,134 exact-image families and 2,543 fixed-degree CRT comparisons. CSV and JSONL gzip encode the same records. `family-summary.csv` is a derived projection, not another primary experiment.

See [data dictionary](../papers/data-guide.md), [fixed plan](../papers/plan.json), [observations](../papers/README.md) and [ordinary proofs](../papers/mathematics.md). The generator/checker source is `ca17fc02bd92ac74aa0058932ae122556ee9f6ee`; source blobs and input hash are bound in manifest.json. It preserves the general Subject degree cap of 64: larger exponents here belong only to the dedicated finite residue experiment.

Run `python pslab.py experiment r3-003 --out build/splits` from the repository root. Calibration, generation and independent checking share a 60-second limit. Each worker has 512 MiB of virtual address space.

Integers encoding sets are hexadecimal strings. Read with arbitrary-precision `int(value,16)`; do not cast to floating point. The [example modulo 37](../papers/counterexample.md) refutes the proposed one-term bound. [Subsequent proofs](../../../guides/results.md) establish monotonicity for unit images of order three.
