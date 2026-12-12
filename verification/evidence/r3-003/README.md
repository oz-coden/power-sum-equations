# R3-003 source-bound self-verification evidence

These are implementation-owner checks, not independent audit. The saved validation source is `8d0a2b591bb6c521b068eeb30cade1826cb1d0ba`. Its tree and21 source blob hashes are recorded in manifest.json, separately from the primary generation source `ca17fc02bd92ac74aa0058932ae122556ee9f6ee`.

- `self-verification.json.gz`: six new stages, including exact independent arithmetic, finite proof auxiliaries,11 unittest, accepted720-file preservation, saved R3-002 summary consistency, standalone finite counterexample.
- `browser.json.gz`: four realHTTP/Chromium observation settings, exact exports and state restoration.
- `browser-exports.zip`: fourJSONL exports and four saved observations,213 exact rows of the unchanged, fully validated R3-002 data. The new complete frontier is a separately checked CLI dataset, not silently displayed through the old UI.
- `counterexample-window.png`: actual existing Observatory at the fixed modulus37/degree12 view (only k≤4).

`python -m verification.check_r3_003_evidence` checks source bindings, allnew data artifact hashes, named report counts, nested successes and exact saved exports. It does not replace mathematical recomputation, independent audit, or finalHEAD CI. The new workflow runs the mathematical stages and this saved-evidence check separately.

The actual GitHub artifact from legacy run48920113518 (source `fa946256bdc3deab3f46a4411f4a40630a6a0390`) was downloaded and its ZIP digest,55-stage report, exact source/tree and R3-002 browser ten views/twelve mutations were checked. Its artifact ID/digest are recorded without copying historical datasets. Legacy assets remain byte-identical. FinalHEAD push/PR jobs provide the final same-HEAD legacy and new checks; their results are linked from PR #10.
