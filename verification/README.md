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
