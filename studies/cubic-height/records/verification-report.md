# R4-001の検証報告

> 当時の検査範囲と結果を記録した資料。現在の実行方法は[再現手順](https://github.com/oz-coden/power-sum-equations/blob/main/guides/reproduction.md)を参照。

実装担当者による自己検証。独立確認とは区別する。[保存証拠と実行manifest](https://github.com/oz-coden/power-sum-equations/blob/main/archive/evidence/r4-001/README.md)は、検査したcommit・tree、正式生成ソース、入力、数学データ、圧縮報告・画面のhashを束縛する。

## 実行結果

| 検証 | 結果 |
|---|---|
| 統合実行 | 旧39工程＋新4工程＝43工程、PASS |
| Python | 旧95＋新12＝107 unittest、PASS。新規に26意味変異と旧資産の変異検査を含む |
| JavaScript | 旧61＋新30＝91群、PASS |
| 既存形式補助 | Lean24補助命題、Z3の3モデル、PASS |
| R4実HTTP・Chromium | 572セルとDOMの一致、過去/現在2版、17意味変異の拒否、読込失敗時の旧状態消去と復旧、PASS |
| 旧10推奨表示条件 | 10条件、合計3059行のexport、復元・来歴・元record逆引き、PASS |
| 保全 | 旧523 pathすべて保持、514 byte不変、9件の限定的変更。保護対象の数学・データ・証拠260ファイルはbyte不変 |

旧CIの境界画面検査も保持する。既存の27レコード・48完全箱・44主datasetと補助辞書・旧保証・監査証拠を検査し、旧guardを無効化・緩和していない。新guardは過去の全blobと比較し、R1～R3/R5/R6およびRQ08以外の行の不変性も確認する。

## 数学的な独立性

新しい有限checkerはH33/H34の全箱を別の部分和分割で再計算し、H33=0、H34=ordered6、side/storage各1、最小高さ34を確認する。生成器・既存探索器・元のpair oracleをimportしない。既存器と代表探索の共有する削減条件は、無削減oracleとの比較で検査する。JSはBigIntとさらに異なる組分けを使う。

通常の被覆論証、独立整数算術、Subject/来歴/履歴の意味検査を組み合わせる。同じchecksumだけを完全性証明としない。有限全解6件は無制限高さの全解数ではなく、Lean補助命題はR4プログラム全体の形式証明ではない。

## commitとの対応

- 正式生成ソース：`40f954c38db2819a463e9e641f6fb50977543252`。
- 保存した統合・画面検査の実行HEAD：`bf48c1f8039f2c6ea740a8a3b1802022065e3d1e`、tree `55e477a0412a97e93b8dda22467da8da1bbf759c`。
- 同HEADの[push CI](https://github.com/oz-coden/power-sum-equations/actions/runs/48762749819)と[PR CI](https://github.com/oz-coden/power-sum-equations/actions/runs/48762922855)：ともにsuccess。

生成元commitと検査実行HEADは異なる役割として記録する。後続の文書・証拠保存commitでは数学的ソースと4 JSONを変更せず、最終HEADでもpush/PRのCIを再実行する。最終SHA・tree・CIへのリンクは、自己参照するcommitを作らず[PR #7](https://github.com/oz-coden/power-sum-equations/pull/7)に記録する。再現方法は[研究記録](https://github.com/oz-coden/power-sum-equations/blob/main/studies/cubic-height/papers/README.md)を参照する。
