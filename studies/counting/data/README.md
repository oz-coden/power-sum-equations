# complete small-box results

`comparison.json` contains 48 complete boxes, all actual ordered solution tuples as decimal strings, separate classification counts, per-modulus and joint filter counts, timings, Python traced memory and run provenance. `comparison.csv` is a flat summary; the JSON is authoritative for actual solution sets and nested metadata. The six files in `certificates/` contain an external request, generated certificate and independently replayed verification verdict.

Generate from the repository root:

```sh
python pslab.py check phase-1 --cff "$cff" --out build/counting-check
python pslab.py experiment phase-1 --out build/counting-replay
```

The saved experiment implementation is commit `266103b04ec18b08b5d467c44a735c6fead898e9`; seven source hashes bind the exact implementation. Regeneration on a later commit records that later SHA. Timings and environment fields are expected to change; mathematical counts and solution sets must agree. There is no randomness. No GCP resource was used; measured cloud cost is zero.

The 16 cases at H=2,4,8 total 289448 ordered candidates, not 289448 distinct equations or nontrivial solutions. Positive boxes use [1,H]; the signed-cubic comparison alone uses [−H,H]. Empty tuples contribute one candidate. Predicate counts overlap and must not be summed as a partition. All solution classes are retained in the baseline; primitive-only filters are used in separate certificate examples, not in the all-solution comparison.

Exact integers remain strings at the interchange boundary; counts should be parsed with arbitrary precision. Schema version 1 identifies this **small-box comparison record**, distinct from the future shard manifest and from the condition-certificate schema. This is not a portable proof of large-search coverage. The independent artifact checker regenerates all 48 boxes by separate recursion and repeated multiplication.

Own text and generated dataset expression are CC BY 4.0 where rights exist. Mathematical facts and numeric solutions carry no added legal restrictions. Third-party references retain their own terms; see [licensing](../../../foundation/docs/licensing.md).
