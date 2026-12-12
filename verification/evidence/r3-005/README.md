# R3-005 検証証拠

実装担当者によるsource-bound自己検証。独立監査ではない。生成sourceは`01f2fd0499f8019965b5ae1948378abe61e5d1eb`、計画は`b647b0964b012d2ee414df4fd8dddec835f895eb`、発見解釈固定は`64aa58d166032df3e82d874ed40c35589de59cf8`。

manifestは別の保存検証source SHA/tree、30 source hash、新規データ全hash、5 artifact hash/容量を束縛する。新しい通常証明6件の独立評価、新規性、人間査読、一般形式化をこの保存証拠で認定するものではない。

- `self-verification.json.gz`：6追加工程。旧68工程はbyte不変workflowで同じ最終HEADへ適用。
- `browser.json.gz`：旧格子教材の新2観察、実HTTP/Chromium、91+343点。
- `browser-exports.zip`：全CSVと保存観察JSON。JSONは旧live source、新データは新sourceと明示。
- `P37.png`,`P127.png`：操作例。

新証拠checkerはCSVの剰余写像、正負整数係数、全整数領域被覆を検算する。旧E01の不正剰余の再束縛fixtureも拒否する。旧正しい証拠・checkerを変更せず、新しい意味検査層を接続した。

[正式実験receipt](../../../datasets/r3-005/execution.json)と[検証報告](../../../research/r3-005/verification-report.md)を併読する。SMT2試行はtimeout/unknownであり、旧Z3の3成功モデルや新しい普遍証明として数えない。
