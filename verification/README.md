# Verification

Run from the repository root with Python 3.12 or later; standard library only:

```sh
python verification/verify.py
python verification/independent_check.py
python verification/check_foundations.py
python verification/check_definitions.py
python verification/check_repository.py
python verification/resource_estimates.py
```

To regenerate the local self-verification record, run `python verification/run_all.py`. The record hashes the Markdown, CSV, Python and manifest-schema inputs. It deliberately does not hash itself. Times in the record are observations of this small validation run, not solver benchmarks.

The main checker verifies decimal-string parsing, exact identities, term counts, normal form, gcd, triviality, cancellation, height and source IDs. The second arithmetic path uses repeated multiplication and does not import the main checker. Both run on the same Python implementation and were authored in the same work session; they do not constitute an external independent audit.

Foundation checks compare residue DP against Cartesian enumeration, exhaust the sixth-power unit-count patterns, verify the intersection argument, compare small-box solution sets with/without sieving, exercise boundary cases and reject deliberately corrupted solution records. These are finite implementation checks in addition to the written proofs, not a proof that all integer solutions outside the boxes have been considered.

Definition regressions reproduce the audit counterexamples, compare two subset algorithms for the written indecomposability predicate, and check its implication to cancellation reduction only under the stated nontriviality condition. They also exercise degree-zero, empty and one-sided tuples, full cancellation, positive-degree one-term-side height ordering, and acceptance of all 27 original records. These are bounded validation helpers, not a new search API or an additional dataset filter.

Repository checks validate IDs, cross references and local Markdown targets. The manifest schema is parsed as JSON and checked for key fields; a full schema engine and semantic experiment-manifest validator are deferred to Phase 2. No remote-URL availability or correctness of every cited proof is certified by these scripts.

## Phase 1 checks

Core tests use Python's standard library. Install the pinned schema/CFF/SMT validation dependencies separately:

```sh
python -m pip install -r requirements-validation.txt
python -m unittest verification.test_phase1 -v
python verification/check_phase1_artifacts.py
python verification/check_smt.py
```

The 14 unittest groups cover independent small-box enumeration, closed counts, transformations, legacy records, 270 residue certificates, malformed certificates and generalized CRT. The artifact checker independently regenerates all 48 saved solution sets and filter counts. It also replays all six saved certificates. The certificate checker imports no `powersum` module; dense state replay and repeated multiplication differ from the generator.

For official CFF validation, download schema version 1.2.0 from `https://raw.githubusercontent.com/citation-file-format/citation-file-format/1.2.0/schema.json`, then supply `--cff-schema /path/to/schema.json` to the artifact checker. The script enforces SHA-256 `0b8d22140da702d766df318dcff3a91af2f39521298dcf36d76315fd99cc169b` before using it. Schema-only validity does not prove mathematical transitions.

With the [pinned Lean executable](../formal/README.md) available, run the combined self-check:

```sh
POWERSUM_LEAN=/path/to/lean-4.19.0-linux/bin/lean python verification/run_phase1.py --cff-schema /path/to/schema.json
```

This writes `verification/phase1-report.json`; it leaves the archived Phase 0 record untouched. The report includes check results and input hashes, and excludes its own content hash to avoid recursion. CI repeats the legacy checks, tests, artifact/CFF validation, nine Lean component proofs and three Z3 models. Passing CI is author-side reproducibility evidence, not an independent audit or proof of unknown-region coverage.

For a single certificate bundle, extract its `request` and `certificate` objects into separate JSON files, then run `python verification/certificate_checker.py request.json certificate.json`. Always select the expected request independently of certificate contents. Resource limits and trusted mathematical bridges are specified in [certificate design](../research/phase-1/certificate-design.md).
