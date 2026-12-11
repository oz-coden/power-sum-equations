# R3-001 execution evidence

The manifest binds the actual committed verification source `307f27afacdfb5000366be57564e8b0e3bb688f5`, its tree, formal data generation source `a7fde6b26f062eee208cb0e0a148f018060fe48e`, source/data hashes and eight saved artifacts. These are implementation-owner checks, not independent review.

The integrated report contains all 43 retained stages plus four R3 stages: 118 Python tests, 104 JavaScript groups, 24 Lean auxiliary lemmas and three Z3 models. Browser reports cover all 572 old/current R4 cells, 18 R4 semantic mutations including the hash-rebound height counterexample, eight new R3 views with CSV/JSONL exports and restore, four fresh-hash R3 semantic mutations, all ten old tours, and the old 23-fixture boundary regression.

The screenshots are unaltered browser output. Counts and hashes in the manifest distinguish auxiliary checks, primary rows and overlapping view exports. A later documentation/evidence commit retains all bound mathematical and viewer source bytes; CI replays the full checks at the final PR head. The final run URLs are recorded in the PR body.

`source-objects.json.gz` preserves four original local source commits, 27 tree objects and 4 superseded blobs. The current checkout and accepted main provide the remaining unchanged blobs. Run `python verification/import_r3_001_history.py` after a fresh clone; the importer verifies the archive digest and every Git object ID, writes the local object store, and never changes refs. The historical source SHA is not relabelled as the API publication commit SHA.
