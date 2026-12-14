# R4-001 verification evidence

[Execution manifest](execution-manifest.json) binds validation source `bf48c1f8039f2c6ea740a8a3b1802022065e3d1e`, its tree, the earlier formal-generation source, four mathematical data files and all evidence hashes. These are implementation-owner checks, not an independent audit.

- `self-verification.json.gz`: all 39 retained checks plus four R4 checks, including 107 Python tests, 91 JavaScript groups, 24 Lean auxiliary lemmas and three Z3 models.
- `boundary-browser.json.gz`: actual loopback HTTP and pinned Chromium; all 572 cells, both versions, 17 hash-rebound semantic mutations, failure-state clearing and recovery.
- `research-tours.json.gz`: all ten retained recommended views, provenance, raw lookup, restore, observation export and 3,059 exported rows.
- [Current witness screenshot](witness.png) and [historical screenshot](historical.png): unaltered browser output.

Transient local path prefixes are replaced by explicit tokens in the compressed reports; original report hashes and the normalization rule are retained. Mathematical values and source SHAs are unchanged. The tour runner does not write a HEAD field; its invocation is paired with the same committed validation session, and final-head CI repeats it.

Generation timings measure one run and Python traced heap, not a universal performance guarantee or whole-process RSS. The new mathematical data total about 24 KiB; compressed verification evidence and screenshots are separate. Reproduction commands appear in the [research record](../../../studies/cubic-height/papers/README.md). CI artifacts supply reports for the final PR head.
