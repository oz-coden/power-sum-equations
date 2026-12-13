# R3-005 M01限定修正の保存検証

検証sourceは`339012e43babd9bd44dae908103b48c10d318212`、treeは
`3e8542657cd49ed7822abf2466b0734838033b1f`。本証拠を追加した最終commitとは別である。
これは修正担当者の自己検証で、独立差分再確認は未実施。

旧保存検証source`80d7d9ec01b8e18ae0023ccc2da2ec0f5896f137`に束縛された
`../r3-005/`は全バイト不変。数学データsourceは引き続き
`01f2fd0499f8019965b5ae1948378abe61e5d1eb`で、数学データとmanifestも不変。

`manifest.json`は37 source hash、全新数学データhash、5正常artifactのhash/容量を束縛する。
`repair-manifest.json`は追加の修正前後記録と上記manifestのhash/容量をまとめる。
後者の各hashは保存時と提出前に照合し、CIでは同じ再束縛fixture検査自体を再実行する。

| ファイル | 内容 |
|---|---|
| self-verification.json.gz | 固定sourceでの既存6工程。unittestは10+7=17件 |
| browser.json.gz | 実HTTP、Chromium136.0.7103.25、434点、56 JSON条件、復旧 |
| browser-exports.zip | 両正常例のJSONと全CSV |
| P37.png、P127.png | 正常状態の実ブラウザ描画 |
| before-reproduction.json、before-fixtures.zip | 旧HEADで両例のinput_hash/version変異4件がPASSとなる再現 |
| rebinding-report.json、fixture-payloads.zip |58の意味変異、再束縛hash/容量、意味検査での拒否位置 |
| all-valid-view-contracts.json | 全218許可設定の既存JS/Python期待view一致 |
| preservation.json.gz |879追跡ファイル基準の4変更・875不変、旧822保全、数学データhash |

56 JSON条件のうち50は単体viewとして不正で、Python・実UI双方が拒否し、描画消去・保存停止・
正常復旧を確認した。残る6は別の正常viewなのでUI単体では受理するが、保存ZIPの固定観察slotへ
置換すると拒否する。さらに2件の他観察CSVへの置換も拒否し、合計58意味変異となる。

修正前4件は旧HEADの隔離checkoutを使う`research/r3-005/m01/reproduce-before.py`で再現できる。
修正後は`python -m verification.r3_005_m01_rebinding --output <別出力先>`で再実行できる。
現行checkerは成功フラグだけで復元可能性を認定せず、JSON全fieldとCSVの関係を再検証する。

最終HEAD/tree・最終8 CI・自己判定はPR #12のM01対応報告に記録する。本文は固定sourceでの
検証記録であり、新規性・優先権・人間査読・一般形式証明の状態は変更しない。
