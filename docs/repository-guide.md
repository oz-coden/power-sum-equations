# リポジトリの読み方

[README](../README.md)から[Phase 2要約](../research/phase-2/executive-summary.md)、[仕様移行](../research/phase-2/definition-migration.md)、[保証とマップ](../research/phase-2/guarantees-and-maps.md)へ進むと現在の意味を確認できる。

| 情報 | 場所 |
|---|---|
| 研究目的・計画 | research/phase-2/research-direction.md、roadmap.md |
| 通常の証明 | research/theory/phase2-propositions.md（T201～T221） |
| 旧証明 | P01～P05、T101～T116。元の正域仮定を保持 |
| 出典・主張 | research/referencesのCSV、propositions.json、field-integration.csv |
| 現API | powersum/v2.py、maps.py、map_cli.py、inference.py、local_v2.py |
| v1互換 | powersum/model.py、counting.py、modular.py |
| 別検査器 | verificationのsubject_contract、map_checker、inference_checker、local_v2_checker |
| 初期セル・断面・証拠 | datasets/phase-2/ |
| 検証操作 | verification/README.md、formal/README.md |
| 権利・引用 | LICENSE.md、docs/licensing.md、CITATION.cff |

Phase 0/1の確定記録を当時の報告と区別する。現在のPhase 2は初回独立監査FAILへの修正と再監査の段階で、過去のPASSを流用しない。空の将来ディレクトリや仮の予想ファイルを増やさず、実際の命題/実験が生じた時点で追加する。
