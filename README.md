# Power-Sum Equations

**Research on Generalized Power-Sum Equations**

一般化べき乗和方程式における整数解の存在性と計算機探索

This independent research project studies how degree, variable count, positive and negative term counts, and a constant affect the existence and distribution of integer solutions to

\[
E(n,p,q,c):\quad \sum_{i=1}^{p}x_i^n-\sum_{j=1}^{q}y_j^n=c,\qquad k=p+q.
\]

The main domain is positive integer bases, with n,p,q nonnegative integers and c an integer. Degree zero, linear equations, empty sums, nonnegative bases and signed bases have explicit, separate contracts. The general formulation belongs to established diagonal Diophantine-equation research; its generalization is not claimed to be new.

The primary goal is to understand mathematical regularities governing existence and distribution. Automated derivation of necessary conditions, proof assistance, search-space reduction and efficient exact searches support that goal. Computational methods may also have independent value in computer science. Finding a particular new identity, including five sixth powers summing to a sixth power, is not a required success criterion.

**Current stage:** Phase 0 passed its independent diff audit and was merged. [Acceptance record](research/phase-0/acceptance.md). Phase 1 provides mathematical structure, local-condition certificates and complete small-box comparisons. Its author-side assessment is **READY for Phase 2 design**, subject to independent review before merging Phase 1. This is not authorization for large unknown-region searches.

## Research materials

- [Phase 1 overview](research/phase-1/README.md) and [executive summary (Japanese)](research/phase-1/executive-summary.md)
- [Equation classes](research/phase-1/equation-classification.md), [counting functions](research/phase-1/counting-functions.md) and [proofs T101–T116](research/theory/phase1-propositions.md)
- [Modular theory](research/phase-1/modular-theory.md), [certificates](research/phase-1/certificate-design.md) and [sixth-power analysis](research/phase-1/sixth-power-analysis.md)
- [Experiments](research/phase-1/comparative-experiments.md), [formal component checks](research/phase-1/formal-verification-study.md), [verification report](research/phase-1/verification-report.md)
- [Research questions and novelty assessment](research/phase-1/research-gap-update.md), [Phase 2 plan](research/phase-1/phase-2-plan.md) and [limitations](research/phase-1/limitations.md)
- [Phase 0 literature survey](research/phase-0/README.md), [known results](research/phase-0/known-results.md) and [reference/claim ledgers](research/references/README.md)

## Relation to existing mathematics

Homogeneous cases include equal sums of like powers, Fermat-type equations and the Euler/Lander–Parkin–Selfridge questions. One-sided sums connect to Waring's problem, while signed cubic representations connect to the sum-of-three-cubes problem. The Prouhet–Tarry–Escott problem imposes simultaneous equalities at multiple degrees and differs from a single equation here.

The [Phase 0 focused review](research/phase-0/sixth-power-status.md) records the source-checked status of five sixth powers versus one on 7–8 December 2026. A six-summand identity is a different problem. Phase 1 derives necessary conditions without claiming a new solution, a new world search bound or a new general asymptotic formula.

## Repository

| Path | Contents |
|---|---|
| `research/phase-0/`, `research/phase-1/` | Survey, definitions, analysis, experiments and plans |
| `research/references/`, `research/theory/` | Traceable references, claims and proofs |
| `powersum/` | Small exact Python reference implementation |
| `verification/` | Separate arithmetic paths, certificate replay and regression checks |
| `formal/` | Nine Lean component proofs and a pinned toolchain |
| `datasets/` | 27 legacy identity/fixture records and 48 complete small-box results |
| `experiments/` | Reproducible bounded experiments; future manifest contract |
| `docs/`, `LICENSES/` | Research policy, reproducibility, notation and licensing |

## Reproduce

Python 3.12+ is used. Core exact arithmetic uses the standard library; schema/CFF and SMT validation use pinned optional validation dependencies.

```sh
python -m pip install -r requirements-validation.txt
python -m unittest verification.test_phase1 -v
python verification/check_phase1_artifacts.py
python verification/run_all.py --output /tmp/powersum-phase0-regression.json
python -m powersum count --n 2 --p 2 --q 1 --c 0 --height 8
```

The count example has two ordered solutions, one same-side permutation orbit. To regenerate the complete comparison, run `python experiments/run_phase1.py`. See [verification instructions](verification/README.md) for the official CFF schema and [Lean instructions](formal/README.md) for the separate formal toolchain.

Exact bases, constants and stored counts use decimal strings at interchange boundaries. Solutions are verified with arbitrary-precision integers and separately implemented arithmetic. No floating-point equality is used as proof. The saved experiment uses commit `266103b04ec18b08b5d467c44a735c6fead898e9` and seven source hashes; all 48 solution sets are independently regenerated by the artifact checker.

## Scope and research integrity

Proofs, known results, conjectures and finite observations are distinguished. AI supports literature work, proof drafts, implementation and documentation; AI generation alone is never evidence of correctness. Author-side checks are distinct from independent audits and human peer review.

Finite negative results do not imply global nonexistence. Congruence feasibility does not imply an integer solution. Certificates here establish necessary conditions or local obstructions, not complete-search coverage. Formal proofs cover components rather than the Python implementation. Timing results are single-run small-box observations, including slowdowns from additional filtering. See [limitations](research/phase-1/limitations.md).

## Citation and Attribution

If you use the findings, datasets, algorithms, or other materials from this project in your research, publications, or software, citation of this project is appreciated.

Where attribution is required by an applicable license, please comply with its terms.

For mathematical facts, ideas, and other materials not subject to copyright or similar rights, citation is encouraged as a matter of scholarly transparency, rather than imposed as an additional legal restriction.

Use [CITATION.cff](CITATION.cff) or cite **oz-coden, Power-Sum Equations: Research on Generalized Power-Sum Equations**, the repository URL and the specific commit used. `oz-coden` is the public project identity, not an assertion of a legal name or institutional affiliation. No DOI or ORCID has been assigned in this repository.

## Licenses

Original source code, schemas and workflows are under the [MIT License](LICENSES/MIT.txt). Original research text and generated datasets are under [CC BY 4.0](LICENSES/CC-BY-4.0.md) to the extent applicable rights exist. Third-party materials retain their own terms. Mathematical facts, ideas and numerical solutions have no additional legal restrictions imposed by this project. [Scope and third-party notices](docs/licensing.md).
