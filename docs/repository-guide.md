# リポジトリの読み方

初めて読む場合は[README](../README.md)、[Phase 1要約](../research/phase-1/executive-summary.md)、[計数定義](../research/phase-1/counting-functions.md)の順を推奨する。

| 情報 | 格納先・追跡方法 |
|---|---|
| 調査済み文献 | research/references/references.csv。確認範囲も読む |
| 数学的主張 | claims.csvのC番号から証明T/文献Rへ |
| 採用定義 | Phase 0確定記録→formal-definitions、Phase 1の追加説明 |
| 通常の証明 | research/theory/、特にT101–T115 |
| 参照計算 | powersum/、verification/test_phase1.py |
| 別経路検査 | verification/certificate_checker.py、check_phase1_artifacts.py |
| 形式化の実物 | formal/PowerSum.lean。範囲は形式証明評価を参照 |
| 実験 | EXP-P1のID→datasets/phase-1/comparison.jsonの行と保存解集合 |
| 次の作業 | research/phase-1/phase-2-plan.md |
| 権利と引用 | LICENSE.md、docs/licensing.md、CITATION.cff |

Phase 0の監査対象報告は履歴として維持する。現在の確定状態は[acceptance.md](../research/phase-0/acceptance.md)。Phase 1は監査前の自己検証資料であり、mainへのマージは独立監査後とする。

空の将来ディレクトリは用意しない。独立した予想が生じた時点でconjectureレコードを追加する。現段階では新しい予想の存在を装うファイルを作らない。CIと検査の操作は[verification/README.md](../verification/README.md)。
