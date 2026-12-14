# Verification

> 現行の入口は [pslab.py](https://github.com/oz-coden/power-sum-equations/blob/main/guides/reproduction.md)。以下の旧構成のパスは実行用の論理名で、保存当時の操作例を含む。

Run from the root with Python 3.12+. Install `requirements-validation.txt` for schema/CFF/Z3 checks, and the separately pinned Lean 4.19.0 toolchain as described in [formal/README.md](../formal/README.md).

```sh
python -m pip install -r requirements-validation.txt
python -m unittest verification.test_phase1 verification.test_phase2 verification.test_phase2_remediation verification.test_dependency_remediation -v
python -m verification.check_phase2_artifacts
```

For the full author-side report, download the official CFF 1.2.0 schema from `https://raw.githubusercontent.com/citation-file-format/citation-file-format/1.2.0/schema.json` and run:

```sh
POWERSUM_LEAN=/path/to/lean python verification/run_phase2.py --cff-schema /path/to/schema.json
```

The CFF file must match SHA-256 `0b8d22140da702d766df318dcff3a91af2f39521298dcf36d76315fd99cc169b`. The command runs the ten legacy command groups and four additional groups, writes `verification/phase2-report.json`, verifies accepted snapshot files against the Phase 1 merge, and preserves accepted older reports. GitHub Actions repeats it and uploads a fresh report. This is author-side validation, not independent re-audit.

## Scope

| Path | Meaning |
|---|---|
| `verify.py`, `independent_check.py` | All 27 original identities/fixtures, separate arithmetic |
| `check_foundations.py`, `check_definitions.py` | Accepted bounded mathematical/definition regressions |
| `check_repository.py` | Ledger IDs and local links; old future-manifest structure only |
| `test_phase1.py` | 14 legacy groups using the explicit v1 API |
| `test_phase2.py` | 14 v2 groups: 1,800 boxes, 2,400 certificates, 3,600 global guard cases, 1,440 finite map cases, transformations and negative tests |
| `test_phase2_remediation.py` | 10 audit-response groups: all 32 predicate conjunctions, all quotients/domains, real enumeration-cap boundaries, quantifier coverage, schema/reference/CLI mutations and seeded differential checks |
| `test_dependency_remediation.py` | 10 residual-finding groups: typed map/view references, source citations, all-node BFS, ASCII/Japanese IDs, review mutations, schema reference inventory and unchanged catalogue mathematics |
| `reproduce_dependency_findings.py` | Residual M01/N-L01 replay at a selected checkout; `--expect-fixed` asserts repaired outcomes |
| `reproduce_phase2_findings.py` | Seven original findings against any selected checkout; `--expect-fixed` asserts the repaired outcomes |
| `check_phase1_artifacts.py` | Regenerate all 48 old solution sets and recheck six old certificates; source hashes bind historical commit blobs |
| `check_phase2_artifacts.py` | 46 map records, seven views/189 member records, 19 inference and four local certificates, three schemas, DAG and reference integration |
| `check_formal.py`, `check_formal2.py` | Nine old plus seven new Lean component proofs and axiom reports |
| `check_smt.py` | Three integer unit-count models; solver result without independent proof replay |

The current primary contract is nonnegative bases and 0^0=1. `powersum.model` and its tests remain the explicit Phase 1 compatibility contract. A passing old undefined-zero-power rejection test does not assert that the v2 API rejects 0^0. [Migration details](https://github.com/oz-coden/power-sum-equations/blob/main/studies/inference/papers/definition-migration.md).

The independent v2 checkers import no `powersum` implementation. Arithmetic, coordinate options, state replay and inference transformations are reconstructed separately. These paths share the author, Python runtime and ordinary mathematical specifications; they are not an external independent audit or a formal proof of all Python code.

## External context and malformed evidence

```sh
python -m verification.local_v2_checker request.json certificate.json
python -m verification.inference_checker subject.json derivation.json
python -m verification.map_checker subject.json record.json
python -m verification.view_checker view.json
python verification/certificate_checker.py v1-request.json v1-certificate.json
```

Always supply the expected subject/request independently. The stored bundles contain examples, not authenticated context. Generation strings are descriptive and not signed. The checkers reject corrupt layers, false conclusions, changed conventions, cyclic/missing parents and invalid transfers under the tested cases. Resource refusal is not nonexistence.

The public map checker validates schema, exact types, ledger/source IDs and mathematical semantics; `_check_semantics` is an internal function with preconditions. CLI and artifact paths use the complete public entry point. The view checker independently checks full sign-split coverage and rejects contradictory fixed/axis p/q scope. See [the remediation record](https://github.com/oz-coden/power-sum-equations/blob/main/studies/inference/records/audit-remediation.md).

The future shard manifest still needs semantic coverage/restart checks. Local-condition and narrow derivation certificates do not establish large-search coverage. Ordinary proofs, finite counterexample checks, kernel-checked components and audits are separately identified in the research reports.

## Phase 3

`run_phase3.py`は旧14工程と新5工程を実行する。新しい有限探索の別算術replay、checkpoint境界、データ全行再検算、Lean新3補題を含む。性能の反復測定とブラウザ任意テストは通常CIから分離する。[詳細](https://github.com/oz-coden/power-sum-equations/blob/main/studies/finite-search/records/verification-report.md)。
