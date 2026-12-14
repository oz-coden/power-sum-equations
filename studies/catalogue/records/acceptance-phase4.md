# Phase 4 acceptance record

> 当時の検査範囲と結果を記録した資料。現在の実行方法は[再現手順](https://github.com/oz-coden/power-sum-equations/blob/main/guides/reproduction.md)を参照。

PR [#5](https://github.com/oz-coden/power-sum-equations/pull/5) was checked and merged on 2026-12-11 JST. The merge uses the audited head, with no additional unreviewed changes.

| Item | Verified value |
|---|---|
| Audited head | `30ebafa263148de6d1ba7dfdc0aa6a88b6f8aaec` |
| Audited tree | `c43a476cb0da41b892141b7e93766eb5b1ce6ac6` |
| Base / accepted Phase 3 | `86807274738f6c1a64dfbde16db1051931784b14` |
| Merge commit / accepted Phase 4 | `77db92199a51b4156f501c6079980a1bf95c5be6` |
| Merge tree | `c43a476cb0da41b892141b7e93766eb5b1ce6ac6` |
| Audited-head push CI | [48576075921](https://github.com/oz-coden/power-sum-equations/actions/runs/48576075921), success |
| Audited-head PR CI | [48576091032](https://github.com/oz-coden/power-sum-equations/actions/runs/48576091032), success |
| Mergeability before merge | clean; no conflict |
| New branch | `research/phase-5`, created at accepted merge commit |

[Final independent AI audit](https://github.com/oz-coden/power-sum-equations/pull/5#issuecomment-7591590695): PASS; M01–M03 resolved; no new mandatory finding. [Independent proof and reproduction](https://github.com/oz-coden/power-sum-equations/pull/5#issuecomment-7591566725). The audit is distinct from human expert peer review. Large unknown-solution searches remain subject to a separate, unmet execution gate.

The equal merge/audit trees establish content identity despite different commit IDs. Both commits remain in history. Phase 5 changes are proposed separately and must not be merged before the required independent review.
