# R3-002 検証報告

> 当時の検査範囲と結果を記録した資料。現在の実行方法は[再現手順](https://github.com/oz-coden/power-sum-equations/blob/main/guides/reproduction.md)を参照。

実装担当者の自己検証。独立監査・人間査読とは区別する。保存した実行はHEAD `bb2e117b407fc7508fbe495e140fd58c436c84ad`、tree `ff63ca310ec797b34bc049d7b72efcf285bd7fc2` に対応する。[証拠manifest](https://github.com/oz-coden/power-sum-equations/blob/main/archive/evidence/r3-002/manifest.json)は22数学/実装source、12データartifact、圧縮報告・全export・実画面へ束縛する。

| 検証 | 結果 |
|---|---|
| 正式生成・別算術 | 35,088主行・873profile、全件一致。校正を含む5.693秒 |
| 新Python | 12 tests、12意味変異を含めPASS |
| 新JavaScript | 15群、同12意味変異を含めPASS |
| 数学補助 | 130の2/3冪偶数次数family、157coset family、168 CRT frontier、11,088 CRT正確集合、依存DAGを照合 |
| 統合 | 既存50＋新5＝55工程PASS |
| 全Python/JS | 174 tests / 166群PASS |
| 既存形式補助 | Lean24補助命題、Z3 3モデルPASS |
| 新実HTTP/Chromium | 10表示、620行の全CSV/JSONL/観察保存、元recordとprofileのSubject、保存view復元、点数上限省略0を確認 |
| 画面異常 | 12 hash再束縛変異で古いsnapshot・表・図・詳細・リンクを消去、直接save呼出しも0、正常復旧 |
| 非同期 | 未選択表の保留中はsnapshot未公開、解放後に検証。遅れた旧選択応答は破棄 |
| 旧資産 | 668 path全保持、667 byte不変。CIに3工程を追加した以外は変更なし |

生成側はpowと巡回bitset、checkerは反復乗算と集合DP、ブラウザは限定した小整数の配列演算を使う。生成側の二ポインタfrontier最適化をcheckerは使わず、全縦列を構成する。全集合、厳密個数、最小frontierを照合し、同件数異集合を受理しない。CSV/JSONL全件照合と転送hashは別の検査である。

P01～P07は通常証明であり、この有限照合を全次数・全法の証明としない。既存Lean補助24件はこれらの一般命題やPython/JS全体の形式化ではない。H01/H02等の有限支持は未証明のまま保存する。

保存ブラウザ検査はpinned Chromium136.0.7103.25、実loopback HTTP、約119.43秒。これは全snapshotの算術検証・export・失敗/復旧を含む検証コストで、生成60秒契約とは別。負例ごとに正常manifestの一致を確認し、同一ページの既検証キャッシュを再利用する。入力が変われば新しい検査barrierを通し、単なるhashの一致から数学的正当性を推定しない。

最終文書・証拠commitでは上記22 sourceと12データを変更しない。最終HEADのpush/PR CIでは、既存50工程、R3-001の42fixture、旧10表示・R3-001の8表示、旧境界とR4現在版、新55工程と新10表示を実行する。最終SHA/tree・CI runリンクは[PR #9](https://github.com/oz-coden/power-sum-equations/pull/9)へ記録し、自己参照commitを避ける。
