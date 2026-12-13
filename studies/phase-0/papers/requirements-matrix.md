# Phase 0 要件対応

「充足」は資料・検査・制限の明示が存在するという自己評価。すべての先行研究の再実行や独立監査済みを意味しない。

| 完了条件 | 対応成果物 | 自己評価 |
|---|---|---|
| 一般式と既存数学問題の関係 | mathematical-background / known-results | 充足 |
| 数学的定義・境界ケース | formal-definitions / elementary-propositions | 定義案と証明を整備、Phase 1で確定 |
| 既知と未解決の区別 | known-results / open-problems | 充足。未取得情報を別のU項目に分離 |
| 主要文献・主張の追跡 | references.csv / claims.csv | 40資料・50主張。原文確認範囲を明記 |
| 6変数6次の最新状況 | sixth-power-status | 最新著者資料まで確認。世界探索下限は未保証 |
| 既知解の機械可読化 | known-solutions.csv | 27件（境界fixtures含む） |
| 厳密整数検算 | verify / independent_check | 全27件を2経路で検算 |
| 探索手法比較 | search-algorithms / existing-projects | 計算モデル・完全性・実測報告を分離 |
| 新規性・実現性評価 | research-questions / research-gap-analysis | 先行自動解析器との直接重複を明示 |
| GCP制約と計画 | computational-resource-plan | 公式参考単価・段階実験・停止条件。実アカウント未確認 |
| 管理と再現性 | docs / experiments manifest schema | 方針・スキーマ整備。実験runnerは後続 |
| 次段階の作業・条件 | roadmap | Phase 1–7と短期経路、具体バックログ |
| 不確実性・限界 | limitations / source-search-log | 未取得文献・境界・性能・独立監査を明示 |
| PRまたは代替成果物 | research/phase-0 branch and PR | GitHub提出後にPRのhead SHAで識別 |

自己検証結果は [verification-report.md](verification-report.md)、実行時の詳細と入力hashは [latest-report.json](../../verification/latest-report.json)。
