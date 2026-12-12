# Adding a research study

The V2 common package is an initial infrastructure increment, not a replacement for the existing Phase/R3 research workflows. New work can adopt stable study and resource identities now without making its code depend on another study's physical path.

## 1. Create a study boundary

Use a stable lowercase ID and keep research-owned code, mathematical statements, data descriptions, verification requirements and evidence together:

```text
studies/<study-id>/
  study.json
  src/
  data/
  verification/
  evidence/
```

Do not move accepted V1 work to this layout as part of a new study. Its migration requires a separately reviewed equivalence record.

## 2. Give every asset an identity

Add each persisted input to the repository-level `resources.lock.json` with:

- a unique `resource_id` independent of its path;
- a version and schema ID;
- SHA-256 over the stored bytes;
- a path relative to the lockfile directory;
- zero or more exact dependency references including each target digest.

Use a new resource version when the bytes or interpretation contract changes. Do not silently update a lock while claiming to reproduce an earlier result. Keep an original lock with each accepted run.

## 3. Record study scope and claims

The study manifest is strict JSON. Its top-level fields are exactly `format`, `format_version`, `study_id`, `version`, `title`, `status`, `scope`, `resources`, and `claims`. Each claim explicitly records its statement, assumptions, epistemic status, and resource IDs. A finite observation must be `observed`, not promoted to `proven`. Open claims remain `open`; no validator changes mathematical status.

Minimal shape (replace every illustrative value with the study's actual scope and content):

```json
{
  "format": "powersum-study",
  "format_version": 1,
  "study_id": "example-study",
  "version": "0.1.0",
  "title": "Example finite study",
  "status": "exploratory",
  "scope": {
    "equation": "sum(x_i^m) - sum(y_j^m) = c",
    "domain": "nonnegative integers",
    "zero_to_zero": 1,
    "height_bound": 10
  },
  "resources": [
    {
      "resource_id": "dataset/example-observations",
      "version": "1.0.0",
      "sha256": "<64 lowercase hexadecimal characters from the lock>"
    }
  ],
  "claims": [
    {
      "claim_id": "OBS-001",
      "title": "Finite-box observation",
      "statement": "State the exact observed property and quantifier range.",
      "status": "observed",
      "assumptions": ["m=3", "height <= 10"],
      "resources": ["dataset/example-observations"]
    }
  ]
}
```

Validate both the manifest and lock before accepting the study:

```sh
python -m powersum_research verify-lock --lock /absolute/path/resources.lock.json
python -m powersum_research verify-study \
  --manifest /absolute/path/studies/example-study/study.json \
  --lock /absolute/path/resources.lock.json
```

The commands work from any current directory. They verify structure, locked identities, digests and bounded file processing; they do not prove the claim or check whether the dataset covers its stated mathematical range.

## 4. Separate generator and oracle

The generator should write a declared schema and provenance record. The oracle should independently reconstruct the arithmetic and coverage from the declared question, not import the generator's mathematical routines. Shared code is appropriate for strict I/O, content hashing and manifest decoding, not for the mathematical computation whose correctness is being tested.

Before calling a run formal, add explicit input ranges, resource budgets, stopping conditions, complete planned-shard coverage, restart semantics, output row uniqueness, source hashes and a checker that rejects semantic mutations. Resource refusal means “not established,” not nonexistence.

## 5. Preserve and report

Keep the original observations, exact integer representations, assumptions, definitions, counterexamples and claim statuses. Distinguish:

- byte identity (same stored bytes);
- data equivalence (same records and typed values);
- mathematical equivalence (same domain, quantifiers, guarantees and claims).

Report the three separately. Use the existing research and verification documentation for established V1 procedures until they have a reviewed V2 replacement.
