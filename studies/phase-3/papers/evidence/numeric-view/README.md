# 数値比較・表示復元の修正証拠

実装担当者の自己検証。独立監査ではない。

- 修正前：`90b65e53f229725921e8f3c709c36cad0e6c7533`
- 修正実装：`cc1979af9ae19664dacc508b991c19e3294c3014`
- 実装tree：`439e7f20df77377e5f038d89023bcf2a3bda2068`
- データ生成実装：`c5f9c27f2562afbcc754a48a5e47400abcb3d1c6`（変更なし）

`summary.json`に結果とsource hashを収録する。`browser-report.json.gz`は新HEADでの実HTTP/DOM検証の全報告。Pythonのgzipで展開するとJSONになる。テストは静的bytesのrequest routingを使っていない。修正前app/contractsも指定git blobからHTTPで配信して比較した。

| 実データ / X / Y | 点数 | 修正前の逆行 | 修正後 |
|---|---:|---:|---:|
| algorithm-performance / total_seconds / search_seconds | 120 | 21 | 0 |
| forward-cost / forward_seconds / output_bits | 585 | 29 | 0 |
| forward-inverse / inverse_seconds / forward_seconds | 522 | 4 | 0 |

各`*-before-numeric-line.png`と`*-numeric-line.png`を比較できる。修正後は全系列とalgorithm/nによる分割系列双方を検査した。polylineの数値X、全点のgeometry、元record ID、表のソートをPython側の参照と照合する。点数だけの合格判定ではない。

主な描画範囲は、通常13×4×2=104、非整数Xの3実データ×2系列構成×4×2=48、10境界fixture×4×2=80、underflow fixture×4×2=8の計240表示。別に固定フィルタ、元M01/M02反例、大きな頻度集計を検査する。全軸の直積、他ブラウザ、巨大データ性能は未検証。

データ異常42件、view異常26件を拒否。古い成功/失敗応答2ケース、読込み中/失敗後の保存停止、選択解除、来歴・表示条件保存、昇降順とラベルの復元・dataset切替も検査した。正常な来歴なし旧version 3条件は説明付きで復元する。

`integrated-report.json`は実装commitで再実行した19工程、70 unittest、JS16群、Lean19補助命題、Z3旧3モデル、16,921行・40探索結果の既存検証、288入力hashを含む。Python Decimalの197値・38,809組・20,000三つ組と実データ数値列の別参照は通常CIにも組み込む。Numberの表現は対象比較関数とは別の組込みStringから得る。

`protected-assets.json`は指定123ファイルのbyte/hash不変性、11生成入力、および実装commitの全追跡ファイルhashを保持する。後続の証拠追加でこれら既存bytesが変わらないことを確認する。`file-sha256.json`はこのディレクトリの自己除外hash一覧。

再実行：

```sh
git checkout --detach cc1979af9ae19664dacc508b991c19e3294c3014
node verification/test_analysis.cjs
python -m unittest verification.test_analysis_numeric -v
python verification/browser_phase3_numeric.py \
  --browser /path/to/chrome-headless-shell --output /tmp/phase3-numeric-browser
```

ブラウザはPlaywright 1.62.0と公式headless shell 136.0.7103.25を使用。binary hashと実HTTP経路はsummaryへ記録した。統合検証は固定validatorとLean 4.19.0を必要とする。最終HEAD/tree・push/PR CIはPR #4の日本語対応報告で固定する。実装自己検証の成功をPhase 3の独立PASS、mainマージや大規模探索の許可とは扱わない。
