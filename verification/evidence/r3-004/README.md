# R3-004 source-bound自己検証証拠

実装担当者による自己検証であり、独立監査ではない。生成sourceと検証sourceを分けて記録する。正式生成は`1f69708f6406769a4436f4a8737f5c9777807af7`、計画は`672a44fa3e1b2406d13fe167c42e4e15fdfee8f0`、発見解釈は`5ed0ef3f1d026ad25d7b790e190cbb4d77d366e5`で固定。

manifestは検証source SHA/tree、対象source hash、データhash、artifact hash/容量を束縛する。通常のCIは過去の保存報告を無条件に信用せず、新規算術・第三経路・変異検査・旧資産保全を再実行する。保存証拠checkerはsource、要約、exportの整合性を担当し、一般数学証明の形式検査を代行しない。

- `self-verification.json.gz`：7追加工程。旧61工程は別workflowで同じHEADへ適用。
- `browser.json.gz`：実HTTP/Chromium4設定、5拒否/回復、エラーなし。
- `browser-exports.zip`：4設定の全CSV/観察JSONと5回復JSON。
- `P37.png`, `P127.png`：正確整数点の操作例。数学的証明の代用ではない。

全主行の生成と独立算術は[正式実行receipt](../../../datasets/r3-004/execution.json)。検証・表示・通常証明と資源計測の範囲は[検証報告](../../../research/r3-004/verification-report.md)を参照する。
