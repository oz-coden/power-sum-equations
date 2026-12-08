# Phase 2 initial guarantee catalogue

The dataset contains 46 typed map cells (86 guarantee claims), seven two-parameter views, 19 inference certificates covering 16 rules, and four version-2 local certificates. These are examples of general mathematical rules, not a complete survey of parameter space. General statements and their proof dependencies remain in `research/references/propositions.json`.

The implementation revision and expanded source/schema/theorem/data hashes are recorded in `metadata.json`. The data is generated from that committed implementation. History is retained per cell. Exact constants, witnesses and cardinal bounds are decimal strings. Infinity, unknown upper bounds and structural triviality are separate fields. `open_problem` explicitly carries literature evidence or null; a finite resource limit is not a literature-open result.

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
| `dependency-impact.json` | Seven-root typed references (guarantee, necessary condition, open problem, source citation) into propositions, cells, view members and certificates |
| `dependency-remediation-before.json` | Residual M01/N-L01 at the clean re-audited target, bound to historical input hashes |
| `remediation-before.json` | Seven findings reproduced at the immutable original audit target, with selected input hashes |

The initial independent audit and the first re-audit were FAIL. Corrected catalogue values, scope guards, public validation and additional tests are documented in [the remediation record](../../research/phase-2/audit-remediation.md). Residual M01/N-L01 corrections are recorded in [dependency remediation](../../research/phase-2/dependency-remediation.md). Author-side successful regeneration is not independent audit approval.

No randomness or cloud resource was used; measured cloud cost is zero. These are standard rederivations and known-theorem corollaries, without confirmed mathematical novelty or a performance claim. Source-code version binding is not authentication that a computation occurred. Own contributions are CC BY 4.0 only where applicable rights exist; mathematical facts/numerical identities have no added legal restriction.
