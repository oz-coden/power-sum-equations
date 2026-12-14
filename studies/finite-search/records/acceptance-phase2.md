# Phase 2確定記録

> 当時の検査範囲と結果を記録した資料。現在の実行方法は[再現手順](https://github.com/oz-coden/power-sum-equations/blob/main/guides/reproduction.md)を参照。

2026-12-09 JST、PR #3をmainへmerge方式で確定した。

| 項目 | 固定値・確認結果 |
|---|---|
| Phase 1 base | `06bc12be7d831407ac596cb29105a5da8bacf02a` |
| Phase 2最終監査HEAD | `af2ab36af92ceed297762ea98f9c4294629a85b2` |
| Phase 2 main merge | `22b752d377c88d158a4f67c0535f92e3f770f4de` |
| tree（HEAD / merge一致） | `2187b9bf7dccbc63ad56b171f1b903393dcee164` |
| マージ直前 | HEAD/base一致、open/unmerged、mergeable=true、clean |
| 監査判定 | PASS、Critical/High/Medium=0、Low N-L02のみ、必須修正なし |
| CI | [push 48125480227](https://github.com/oz-coden/power-sum-equations/actions/runs/48125480227)、[PR 48125493362](https://github.com/oz-coden/power-sum-equations/actions/runs/48125493362)ともcompleted/success |
| マージ操作 | expected_head_shaを指定し、監査対象外HEADへの移動を拒否する条件で実行 |
| Phase 3起点 | 確定mainから`research/phase-3`を作成 |

[最終独立監査](https://github.com/oz-coden/power-sum-equations/pull/3#issuecomment-7543811570)、[前回再監査](https://github.com/oz-coden/power-sum-equations/pull/3#issuecomment-7525474314)、[依存追跡修正報告](https://github.com/oz-coden/power-sum-equations/pull/3#issuecomment-7526283821)を取得した。最終監査の証拠ZIPは148,007 bytes、SHA-256 `548fd43e6d60b24f9c7e8494c58dd4a332b0052f546d133de193b78cea4f828d`。同梱manifestの28ファイルを検算した。報告には独立抽出640参照、137始点、14統合工程、48テスト群、Lean 16補題、Z3 3モデルの確認がある。過去の独立監査を今回の実装担当者による検証と混同しない。

## N-L02

`10911860f2ff7c5d13349df33a4dde2116b272c4`を独立修正コミットとして追加した。ASCII命題IDにUnicode数字文字が直接接する場合、`str.isdigit()`で部分抽出を抑止する。日本語隣接の正規IDは維持。全角・アラビア/インド・混合・上付き数字・数字文字の境界、未知正規IDの拒否を検査した。既存37命題・16規則の参照レビュー、保存依存索引は不変。

Phase 2の監査対象や履歴を変更しない。受入済みmetadataのhashは歴史commitに対して再検査する。Phase 3で変更した依存抽出器、継続検証器、workflowとappend-only文献/主張/分野台帳には、明示的な移行許可と新しい入力hash検査を適用する。旧数学エンジン、137ノードDAG、46セル、7断面、保存証明書の現行byte一致も別途確認する。

境界補足：漢数字の「一」「三」やローマ数文字は数字文字（isdigit）ではないため、日本語本文との境界として保持する。例：`T201一部`は正規T201を抽出する。全角・アラビア/インド・上付き数字等の混合IDは抽出しない。
