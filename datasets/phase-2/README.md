# Phase 2 initial guarantee catalogue

The dataset contains 46 typed map cells (86 guarantee claims), seven two-parameter views, 19 inference certificates covering 16 rules, and four version-2 local certificates. These are examples of general mathematical rules, not a complete survey of parameter space. General statements and their proof dependencies remain in `research/references/propositions.json`.

The implementation revision is `edc489decb07257a9499f541c9fe952f1a2ad026`, bound by 26 source/schema/data hashes in `metadata.json`. The data was generated from that committed implementation. History is retained per cell. Exact constants, witnesses and cardinal bounds are decimal strings. Infinity, unknown upper bounds and structural triviality are separate fields.

```sh
python experiments/run_phase2.py
python -m verification.check_phase2_artifacts
```

Regeneration records the current implementation revision. Mathematical outputs must agree when the implementation is unchanged; timestamps may differ. Validation checks both current source hashes and the recorded revision's blobs, independently checks all cells and certificates, validates three schemas, verifies all view labels/symbols and the 137-node acyclic dependency graph, and checks all 50 reference-integration rows.

| Files | Meaning |
|---|---|
| `map.json` | Subjects, bounds, constructions, witnesses, source/proof IDs and cell history |
| `views/*.json`, `views/*.md` | Exact fixed parameters or explicit sign-split quantifiers; no silent count aggregation |
| `certificates/*.json` | External expected subject, bounded derivation and independent replay verdict |
| `local/*.json` | External request, residue/gcd/nonzero evidence and replay verdict |
| `metadata.json` | Implementation, hashes, environment, dependency impact example and scope |

No randomness or cloud resource was used; measured cloud cost is zero. These are standard rederivations and known-theorem corollaries, without confirmed mathematical novelty or a performance claim. Source-code version binding is not authentication that a computation occurred. Own contributions are CC BY 4.0 only where applicable rights exist; mathematical facts/numerical identities have no added legal restriction.
