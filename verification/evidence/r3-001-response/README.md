# Corrected R3-001 execution evidence

This is a self-verification receipt submitted for independent differential audit. It does not declare independent acceptance or authorize a main merge.

The implementation source is `3ba2fdff5e86ce14ee8b8b82f1a957ad0dc9d1ae`. The saved execution source is `8c91cfc8eeca49be1123aff28df26f092d4c7e05`, tree `c2e171c18ded2e96227a9607369abf0cf3cb1891`. The final review HEAD includes this receipt and is recorded on PR #8. Historical generation `a7fde6b...` and execution `307f27a...`, their 35-object archive, the original mathematical data and proof files remain unchanged.

`manifest.json` binds 17 current source files to the real execution commit, retained mathematical inputs, and 12 artifacts. `python -m verification.check_r3_response_evidence` verifies these bindings, compressed and expanded hashes, report HEADs where embedded, stage counts, exact view totals and semantic rejection results. The older tours report did not embed a HEAD; this manifest records its execution context without changing that report. Final-head CI reruns it separately.

- `integrated.json.gz`: 50 stages, including the retained 47 and the added Python/JS/scoped-preservation checks.
- `normal-browser.json.gz`, `exports.json.gz`: eight views, 1,515 exported rows and 1,503 points. The bundle contains all eight JSONL, CSV and observation outputs. Twelve null saturation thresholds remain in tables/exports.
- `semantic-browser.json.gz`, `fixture-index.json.gz`: 42 rehashed semantic mutations; prior snapshot clearing, direct event-handler save/export guards, recovery, delayed-response discard, no post-barrier profile fetches. The index binds the generated fixture bodies/views; the public fixture generator recreates them.
- `old-tours.json.gz`, `old-boundary.json.gz`, `r4-browser.json.gz`: 10 retained views/3,059 exports, 572 old cells/23 fixtures, and R4 current/historical versions/18 fixtures.
- `performance.json.gz`: same-browser single-run navigation-to-ready and page JS-heap comparison for eight views at the audited and corrected sources. JS heap is not OS RSS or virtual memory.
- `receipt-mutations.json.gz`: rejection of amended digest, commit and source-list corruption.
- Two unaltered real-browser rejection screenshots.

To reproduce, check out the saved execution source in a separate clone, restore historical objects, install the pinned validation dependencies and Chrome headless shell 136.0.7103.25, and run the commands in `research/r3-001/audit-response.md`. The fixture generator is `python -m verification.r3_response_fixtures --output /tmp/r3-fixtures`; browser validation is `verification/browser_r3_response.py`. The saved source has the corrected contract and its validator amendment receipt; the final branch adds this execution evidence and its checker.
