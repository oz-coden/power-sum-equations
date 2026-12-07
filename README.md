# Power-Sum Equations

**Research on Generalized Power-Sum Equations**
一般化べき乗和方程式における整数解の存在性と計算機探索

An independent research project on integer solutions, mathematical structure and reproducible computational searches for

\[
\sum_{i=1}^{p}x_i^n-\sum_{j=1}^{q}y_j^n=c.
\]

The core domain is positive integer bases, nonnegative term counts and integer c, with n ≥ 2 as the main research range. Degree zero, linear equations, empty sums, nonnegative bases and signed bases are distinguished explicitly. The formulation is part of established diagonal Diophantine-equation research; the generalization itself is not claimed to be new.

The project studies necessary conditions, safe modular filters, search-space reduction, algorithm selection and verifiable finite-search coverage. Mathematical proofs, known results, conjectures and finite computational observations are recorded separately. Software is a research tool; solving a particular open problem is not a required success criterion.

**Current stage:** Phase 0 audit-response revision, submitted for an independent diff review. Author-side validation reports READY FOR RE-AUDIT; this does not replace the independent audit's CONDITIONAL PASS with a PASS. See the [audit response](research/phase-0/audit-response.md) for the three required corrections and acceptance checks.

## Start here

- [Phase 0 executive summary (Japanese)](research/phase-0/executive-summary.md)
- [Mathematical definitions](research/phase-0/formal-definitions.md) and [background](research/phase-0/mathematical-background.md)
- [Known results](research/phase-0/known-results.md), [open problems](research/phase-0/open-problems.md) and [sixth-power status](research/phase-0/sixth-power-status.md)
- [Research questions](research/phase-0/research-questions.md), [algorithm comparison](research/phase-0/search-algorithms.md) and [roadmap](research/phase-0/roadmap.md)
- [Limitations](research/phase-0/limitations.md) and [verification report](research/phase-0/verification-report.md)

## Relation to existing mathematics

The homogeneous case includes equal sums of like powers, Fermat-type equations and the Euler/Lander–Parkin–Selfridge questions. One-sided sums connect to Waring's problem, while signed cubic representations connect to the sum-of-three-cubes problem. The Prouhet–Tarry–Escott problem imposes simultaneous equalities at several degrees and is not the same as a single equation here.

The specific positive equation with five sixth powers summing to a sixth power remains open in the sources checked on 7–8 December 2026. A recently published identity with **six** sixth-power summands is a different, seven-variable problem. See the [focused report](research/phase-0/sixth-power-status.md) for the source and exact-verification limits.

## Repository

| Directory | Contents |
|---|---|
| `research/phase-0/` | Literature review, definitions, research gaps and plans |
| `research/references/` | Reference and claim ledgers, with source-inspection status |
| `research/theory/` | Propositions with explicit proofs |
| `research/log/` | Search provenance and unresolved source issues |
| `datasets/` | Selected exact identities and boundary-validation fixtures |
| `verification/` | Exact arithmetic and bounded consistency checks |
| `experiments/` | Future experiment record contract |
| `docs/` | Notation, research policy and reproducibility rules |

## Reproduce the checks

Python 3.12+ and its standard library are sufficient:

```sh
python verification/verify.py
python verification/independent_check.py
python verification/check_foundations.py
python verification/check_definitions.py
python verification/check_repository.py
python verification/resource_estimates.py
```

See [verification details](verification/README.md). Integer values are stored as decimal strings, including JSON arrays inside CSV cells. Floating-point equality is never used to verify an identity. A second arithmetic code path cross-checks every curated record.

## Scope and limitations

The dataset is selective. Verifying an identity does not prove minimality, discovery priority or completeness of an earlier search. Finite negative results are not nonexistence proofs, and passing congruence tests does not establish an integer solution. Some original source passages and historical search endpoints remain unconfirmed; these are listed explicitly. Potential research contributions require comparison with existing code, including an already-published modular reachability analyzer.

The cloud plan uses official reference pricing with stated assumptions; actual credit, expiry, quota and current SKU prices must be checked before execution. Large runs require prior correctness, resource and restart validation.

No project license has been assigned. Options for research text, datasets and code are recorded in the [research policy](docs/research-policy.md) for the researcher's decision. Third-party materials retain their own rights.
