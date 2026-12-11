# Power-Sum Equations

**Research on Generalized Power-Sum Equations**

一般化べき乗和方程式における整数解の存在性と計算機探索

This independent research project studies mathematical regularities governing the existence, number, distribution and structure of solutions to

\[
E(m,p,q,c):\quad\sum_{i=1}^{p}x_i^m-\sum_{j=1}^{q}y_j^m=c.
\]

Degree m, the positive and negative term counts p,q, and the integer constant c are independent parameters. The total variable count is k=p+q. Code retains `n` for degree. The **current primary domain is nonnegative integers, with the explicit convention 0^0=1** and empty sums equal to zero. Repeated bases, common terms and scaled solutions are allowed. Positive-integer solutions and additional restrictions are separate, explicit solution sets.

The first objective is solvability itself. Three complementary approaches expand what can be guaranteed:

- **Existence:** sufficient conditions, constructive proofs, generating families, lower bounds, infinitude and propagation between equation families.
- **Nonexistence:** obstructions, necessary conditions, upper bounds and structural restrictions, including sound contraposition between families.
- **Undetermined cases:** exact searches, safe pruning, counterexamples, conjecture evaluation and independently checkable evidence.

Counting, distribution, primitive solutions, minimality and decomposition are additional research dimensions. General propositions and their special cases are studied with explicit proof dependencies. Software supports mathematics, while resulting computational and verification methods may have independent research value. Solving a particular open problem is not required for project success. The general equation format itself is not claimed to be new.

**Current stage:** Phases 0–5 passed independent AI audits and are merged. Phase 5 was finalized at `42aab7e7cfe986f59dc1e32bd7549e53e83c1fda`, with the audited tree `e29d48a7c10ac21a00a21346bf30f14af14a5fe9`. Continuing research R4-001 resolves the two previously undetermined cells in the initial 572-cell boundary: 252 existence guarantees and 320 nonexistence guarantees. This completes only that specified parameter region. The R4-001 changes are submitted separately for independent review; large unknown-region searches remain gated.

## Start here

- [R3-001: wide experimental mathematics, exact period explanations and counterexamples](research/r3-001/README.md), [new data and saved observation conditions](analysis/r3-001-tours.html). R4-001 is finalized at `a9af8652f05c83cfdb0f2adc6d067745c44ef304`; R3-001 is a separate result pending independent review.

- [R4-001: cubic witnesses, complete finite boxes and the initial boundary](research/r4-001/README.md), [current versioned boundary viewer](analysis/r4-001.html), and [preserved Phase 4/5 viewer](analysis/boundary.html).

- [Phase 5 integration and continuing research](research/phase-5/README.md), [56 propositions](research/phase-5/proposition-catalogue.csv), [RQ crosswalk](research/phase-5/rq-crosswalk.md) and [six research tracks](research/phase-5/research-tracks.md).
- [Standalone recurrence correction note, English/Japanese and reproduction](research/notes/power-residue-recurrence/README.md). The ordinary proof of T412 passed independent AI evaluation; mathematical novelty, priority and human expert peer review remain unconfirmed.
- [Researcher data guide](research/phase-5/researcher-guide.md) and [ready-to-use Observatory tours](analysis/tours.html): 44 datasets, 160,250 primary rows, plus a separate 10,138-row exact-image dictionary.

- [Phase 4 research results](research/phase-4/README.md), [mathematical explanations](research/phase-4/mathematical-results.md), [interactive data use](research/phase-4/observatory-guide.md), [exact datasets](datasets/phase-4/README.md)

- [Phase 3 overview](research/phase-3/README.md), [local interactive observatory](analysis/README.md), [data dictionary](research/phase-3/data-dictionary.md) and [results](research/phase-3/results.md)

- [Phase 2 overview](research/phase-2/README.md), [summary](research/phase-2/executive-summary.md) and [research direction](research/phase-2/research-direction.md)
- [Definition migration](research/phase-2/definition-migration.md), [solution sets](research/phase-2/solution-sets.md), [proofs T201–T221](research/theory/phase2-propositions.md)
- [Propagation rules](research/phase-2/propagation-rules.md), [representable constants](research/phase-2/constant-sets.md), [rederivation study](research/phase-2/rederivation-study.md)
- [Guarantees and maps](research/phase-2/guarantees-and-maps.md), [inference certificates](research/phase-2/inference-and-certificates.md), [proof dependencies](research/phase-2/dependencies.md)
- [Initial catalogue](datasets/phase-2/README.md), [verification report](research/phase-2/verification-report.md), [limitations](research/phase-2/limitations.md) and [roadmap](research/phase-2/roadmap.md)
- [Literature/claim ledgers](research/references/README.md), [Phase 0 survey](research/phase-0/README.md) and [archived Phase 1](research/phase-1/README.md)

## Why the solution set matters

For m≥1,c=0, the nonnegative all-zero point always exists. If both sides have terms, zero-padded cancellation families already give infinitely many solutions. This does not settle the positive-integer or cancellation-free problems.

For example, x³+y³=z³ has no positive-integer solution by Fermat's Last Theorem, but its nonnegative solutions are the two rays (t,0;t) and (0,t;t). They give exactly two ordered primitive solutions, or one same-side permutation orbit. These are different guarantees about explicitly different sets.

The project connects to diagonal Diophantine equations, equal sums of like powers, Euler/Lander–Parkin–Selfridge questions, Waring-type representation, local solvability and integer-point counting. Prouhet–Tarry–Escott imposes simultaneous equations at multiple degrees and differs from a single equation here. [Source integration](research/phase-2/literature-integration.md).

## Use the reference tools

Python 3.12+ is used. Install the validation dependencies when running schema/CFF/SMT checks:

```sh
python -m pip install -r requirements-validation.txt
python -m powersum count --n 0 --p 1 --q 0 --c 1 --height 0
python -m powersum.map_cli --n 3 --p 2 --q 1 --c 0 --primitive
python -m powersum.map_cli --n 3 --p 2 --q 1 --c 0 --domain positive
python -m unittest verification.test_phase1 verification.test_phase2 verification.test_phase2_remediation -v
python -m verification.check_phase2_artifacts
```

The count example includes the base zero and returns one solution. The two map examples return exact count 2 and nonexistence respectively. `from powersum import Equation, Subject` uses version 2. The explicit `powersum.model` compatibility API retains version 1; see [migration](research/phase-2/definition-migration.md). Historical positive-domain results are preserved with their original assumptions and revisions.

The saved Phase 2 catalogue binds its implementation commit and expanded code/schema/theorem/data inputs in [metadata.json](datasets/phase-2/metadata.json). Regenerate from committed sources with `python experiments/run_phase2.py`; metadata may change. [Verification instructions](verification/README.md) include the pinned official CFF schema, Lean 4.19.0, seven-finding reproduction and complete public map/view checkers.

Start the interactive analysis of the checked-in compressed datasets:

```sh
python analysis/serve.py
# Open http://127.0.0.1:8765/analysis/tours.html
```

The viewer supports exact integer filters, sortable tables, axes/series, heatmaps, scatter/line/frequency plots, raw-record lookup and observation/data export. Plot coordinates are approximate; stored integers remain exact. [Hypotheses and counterexamples](research/phase-3/hypotheses-and-observations.md) are kept separate from proven propositions.

## Repository

| Path | Contents |
|---|---|
| `research/phase-0/`, `phase-1/`, `phase-2/`, `phase-3/`, `phase-4/`, `phase-5/` | Accepted prior work and current theory, analysis and plans |
| `research/theory/`, `research/references/` | Proofs, source/claim ledgers, integration and dependency graph |
| `powersum/` | Versioned exact reference APIs, guarantees, map queries and bounded inference |
| `verification/`, `formal/` | Separate checking paths, schemas, regressions and Lean component proofs |
| `datasets/` | 27 original records, 48 Phase 1 boxes, the accepted Phase 2 catalogue and bounded Phase 3/4 data |
| `experiments/` | Reproducible bounded examples and future search-manifest contract |
| `docs/`, `LICENSES/` | Research, reproducibility, notation, rights and citation policy |

## Integrity and limits

Known results, ordinary proofs, conjectures and finite observations are distinguished. AI supports research, proof drafts, implementation and documentation; AI generation alone is not evidence of correctness. Author-side checks, independent AI audits and expert peer review are distinct.

Passing congruence conditions does not establish an integer solution. Finite negative results do not establish global nonexistence. Certificates here check local conditions and narrow derivations, not large-search coverage. Lean covers components, not the entire Python implementation. General rule application, modular analysis and certificate separation have prior art; mathematical novelty is not yet confirmed.

Cloud execution requires separate prior-range, coverage, restart, stopping and current budget/quota validation. Historical pricing and credit figures are not current account information.

## Citation and Attribution

If you use the findings, datasets, algorithms, or other materials from this project in your research, publications, or software, citation of this project is appreciated.

Where attribution is required by an applicable license, please comply with its terms.

For mathematical facts, ideas, and other materials not subject to copyright or similar rights, citation is encouraged as a matter of scholarly transparency, rather than imposed as an additional legal restriction.

Use [CITATION.cff](CITATION.cff), the repository URL and the specific commit used. `oz-coden` is a verified public pseudonym; no legal name, affiliation, ORCID or DOI is inferred.

## Licenses

Original source code, Lean code, schemas and workflows are [MIT](LICENSES/MIT.txt). Original research text and dataset contributions are [CC BY 4.0](LICENSES/CC-BY-4.0.md) to the extent applicable rights exist. Third-party materials retain their own terms. Mathematical facts and ideas acquire no additional legal restriction. [Scope and notices](docs/licensing.md).
