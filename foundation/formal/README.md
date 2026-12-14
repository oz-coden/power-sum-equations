# Formal component checks

Nine Lean component theorems in `PowerSum.lean` are checked with Lean 4.19.0 and Std only. No Mathlib dependency is needed. These are component proofs, not a verified Python checker or an end-to-end formalization of T112.

```sh
python pslab.py check phase-1 --cff "$cff" --out build/components
```

Follow the [toolchain setup](../../guides/reproduction.md) and run from the repository root. Z3 checks three integer unit-count counterexample models for UNSAT; its proof trace is not independently replayed.

Pinned Lean release: [v4.19.0](https://github.com/leanprover/lean4/releases/tag/v4.19.0), Linux x86_64 archive `lean-4.19.0-linux.tar.zst`, 343842845 bytes. The locally observed SHA-256, also enforced in CI, is `6fe3ce97a58f44e2b3567d455b994eacec5bfe9ae7774f2a573444480ba813fe`. This is a recorded download checksum, not an independently published official digest. Source release commit: `6caaee842e94` (version output).

The script rejects proof omissions and custom axiom declarations, compiles all nine theorems and inspects each axiom report. Standard foundational dependencies, where used, are `propext`, `Classical.choice`, `Quot.sound`; their use is reported rather than hidden. The residue-table statements are explicitly over Fin7/Fin8/Fin9. The integer-to-residue and subset-state arguments are documented as ordinary proofs in [T110–T112](../papers/theory/phase1-propositions.md).

See [the evaluation](../../studies/counting/papers/formal-verification-study.md) for the boundary between finite SMT checks, kernel-checked lemmas and the mathematics claimed by the project.

## Version 2 additions

`Phase2.lean` adds seven Std-only component proofs: zero powers, degree-zero sums, concatenation, positive-degree zero extension, power-of-power, scaling powers and a finite square-difference mod4 obstruction. Run `python pslab.py check phase-2 --out build/rules` with the same pinned `POWERSUM_LEAN`. The original nine proofs are preserved. These sixteen components are not an end-to-end formalization of cardinalities, map rules or Python. See [scope](../../studies/inference/papers/formal-verification.md).
