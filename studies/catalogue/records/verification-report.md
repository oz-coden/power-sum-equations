# Phase 5 検証結果

> 当時の検査範囲と結果を記録した資料。現在の実行方法は[再現手順](https://github.com/oz-coden/power-sum-equations/blob/main/guides/reproduction.md)を参照。

## 確定と保全

Phase4は監査HEAD `30ebafa263148de6d1ba7dfdc0aa6a88b6f8aaec` と同じtree `c43a476cb0da41b892141b7e93766eb5b1ce6ac6` でmerge `77db92199a51b4156f501c6079980a1bf95c5be6` へ確定した。新しい保全checkerは全474pathを比較し、466ファイルのbyte不変を確認。既存の変更8pathは状態・文献・案内・CI・旧guardの案内2ファイル許容に限定する。数学・コード・データ・保存証拠に属する246ファイルは全て不変であり、他の旧資料も許容path以外は不変である。

T412の本文は変更していない。T412/C121のstatement・assumptions・dependencies・出典と、C121の数学的条件を保存し、review状態だけを更新した。旧候補状態と昇格履歴を別に保存した。新規性・優先権は未確定、一般形式証明と人間査読は未実施のまま検査する。

## 実行結果

| 検査 | 結果 |
|---|---|
| 既存統合34工程＋Phase5追加5工程 | PASS、計39工程 |
| unittest | 既存89件＋追加6件＝95件、全成功 |
| JavaScript | 既存61群維持・成功 |
| Lean | 既存24補助命題を再検査、一般T412の形式証明ではない |
| Z3 | 既存3モデル成功 |
| 既知整数解・独立箱 | 27レコード、48完全箱を維持・再検査 |
| 台帳・依存DAG | 56命題、186宣言、121主張、66文献、循環なし |
| 保存データ | 主表160250行、補助pool10138行のhash・実件数一致 |
| 日英ノート | 番号付き7数式の対応、量化条件・唯一例外・適用外の契約一致 |
| 最小反例 | 標準Python単独実行で左3・右4 |
| 独立有限比較 | 544像、510一般公式、109漸化式条件、一致 |
| E(3,1,3,4)のmod9 | 全6561組、適合81組が必要条件と一致 |
| 10表示条件の実ブラウザ | hash来歴・軸/条件・URL復元・元record・全抽出export3059行、一致 |
| 境界実ブラウザ | 全572セル、242初期/250最終証人、23不正改変拒否、成功 |
| 追加拒否テスト | 新規性/人間査読の不正昇格、命題改変、未知field、stale hash、boolean、日英符号変更を拒否 |
| PDF | 英語5頁・日本語4頁、全頁ラスタ化確認、CJK/数学フォント埋込み |

コミット済みソース `34103b02c118cb29e09b907b9f32a47af71d8ada` に対してローカル39工程を実行し、合計約94.41秒だった。速度保証ではない。同ソースの[push CI48721695721](https://github.com/oz-coden/power-sum-equations/actions/runs/48721695721)と[PR CI48721791315](https://github.com/oz-coden/power-sum-equations/actions/runs/48721791315)も成功した。報告・証拠の追記コミットと検査ソースコミットを区別し、最新HEADのCIを別に確認する。

## 再現と保存証拠

[実行manifest](https://github.com/oz-coden/power-sum-equations/blob/main/archive/evidence/phase5/execution-manifest.json)はsource commit/tree、12入力hash、入力仕様hash、保存artifactの圧縮・展開hashを持つ。保存された実行はそのソースの検査であり、後のHEADを検査したものと読み替えない。[証拠一覧](https://github.com/oz-coden/power-sum-equations/blob/main/archive/evidence/phase5/README.md)。最終CIでは保存証拠hashの補助検査も別に実行する。

```sh
python -m pip install -r requirements-validation.txt
# 公式CFF1.2 schemaとLean4.19.0を既存CIと同じ方法で準備
POWERSUM_LEAN=/path/to/lean python verification/run_phase5.py --cff-schema /path/to/schema.json --output /tmp/phase5-report.json
python -m verification.check_phase5_evidence
python verification/browser_phase5.py --browser-executable /path/to/chrome-headless-shell --output /tmp/phase5-browser
python verification/browser_boundary4.py --browser-executable /path/to/chrome-headless-shell --output /tmp/boundary-browser
```

固定配布物のhashは[CI](https://github.com/oz-coden/power-sum-equations/blob/main/archive/workflows.json)に記録する。通常CIは保存性能の再生成や速度閾値を要求しない。既存100899剰余条件等の再検査は監査済み実装の回帰であり、独立監査を新たに名乗るものではない。

残る限界は[limitations.md](https://github.com/oz-coden/power-sum-equations/blob/main/studies/catalogue/papers/limitations.md)。追加原著の未取得や専門家評価は公表・新規性確認の課題であり、数学的適用範囲や実装の未確認失敗を隠すものではない。
