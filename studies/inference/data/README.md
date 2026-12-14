# Existence and counting maps

Each cell in [the map](map.json) records the equation, domain, quotient, predicates and available guarantees. Exact constants and cardinal bounds use decimal strings. An unknown upper bound differs from infinity. A finite search limit alone cannot establish that a question is open in the literature.

[Views](views) group cells along two axes. [Inference certificates](certificates) and [local certificates](local) carry the hypotheses needed for each deduction. The [proof graph](../../../foundation/papers/references/propositions.json) records dependencies. [Metadata](metadata.json) identifies the inputs used to generate the saved data.

After [setting up the tools](../../../guides/reproduction.md), run these commands from the repository root.

```sh
python pslab.py check phase-2 --out build/map-check
python pslab.py experiment phase-2 --out build/map-replay
```
