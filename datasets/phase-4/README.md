# Phase 4 experimental data

143,329 exact or explicitly bounded summary records in 31 datasets, plus 10,138 deduplicated exact residue-image/fiber profiles. Degree0..100 and moduli2..1000 are dedicated finite-ring experiments; the general Subject/search/checker degree64 cap is unchanged.

The manifest binds decompressed JSONL SHA-256, sizes, row counts, generating source revision and input hash. Both JSONL.gz and CSV.gz are supplied; decimal strings preserve integers beyond IEEE754 safety. Image pools are linked per modulus block. Do not interpret finite absence as global nonexistence.

See [data dictionary](../../research/phase-4/data-dictionary.md), [actual results](../../research/phase-4/results.md), [regeneration](../../research/phase-4/experiment-spec.md) and [interactive use](../../research/phase-4/observatory-guide.md).

```python
import gzip, json
from pathlib import Path
root = Path("datasets/phase-4")
manifest = json.loads((root / "manifest.json").read_text())
entry = next(e for e in manifest["datasets"] if e["id"] == "constant-images-m2")
with gzip.open(root / entry["path"], "rt") as f:
    rows = [json.loads(line) for line in f]
# Use int(row["c"]) / int(row["count"]), without float conversion.
```

Our generated data are CC BY4.0 to the extent rights apply; mathematical facts are not subject to an extra restriction. External materials retain their original terms. Timing records are observations, not mathematical complexity bounds.
