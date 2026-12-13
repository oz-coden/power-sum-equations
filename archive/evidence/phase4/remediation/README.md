# Phase 4監査対応の実行証拠

本ディレクトリは実装担当側の回帰検証であり、独立差分再監査の代用ではない。

`execution-manifest.json`は実行対象SHA/tree、実際の入力198ファイルのSHA-256、保存証拠のbytes/hash、原資料のURL/hashを記録する。統合検証と実ブラウザはともに`a0737579e2b0403e3eca891beebd881997cb170b`を対象とした。後から追加した本証拠commitのSHAを過去の実行対象として記録し直さない。証拠追加後の最終HEADはpush/PR CIで検証する。CIのcheckoutはPRのhead SHAを明示的に選択する。

| 証拠 | 内容 |
|---|---|
| `integrated.json.gz` | 既存28＋追加6工程。89 unittest、既存JS21＋境界40群、Lean24補助命題、Z3の3モデル、全剰余・データchecker、保証と仮説の意味検査、保全比較 |
| `boundary-browser.json.gz` | 実HTTP server＋Chromiumによる572セルの全詳細DOM、3段階状態、242初期・250最終証人、23異常fixtureの拒否、失敗時snapshot破棄・再読込み回復 |
| `phase3-browser.json.gz` | 既存13データセット、数値・巨大整数・underflow、未使用Y、来歴、不正復元、ソート方向、非同期race、検証失敗後の保存停止 |
| `phase4-observatory-browser.json.gz` | 主Observatoryの31データセット契約、分割読込み、全行頻度、正確export、巨大整数、境界リンク等の10操作 |
| `cell-*.png` | 初期存在、合同障害、符号障害、T411、R008文献伝播の5代表セルの実画面 |
| `rejected-*.png` | 元のmanifest SHA改変・負基数証人を実画面で拒否した状態 |
| `Mathar-equation29.png` | R060の2017-11-10版、式29付近のPDF画像 |

正常系と異常fixtureは同じloopback HTTP経路から読み込む。異常fixtureでは、変更対象以外の関連hashを必要に応じて再計算し、単なる転送hash不一致だけに検査が偏らないようにする。詳しいコードは`verification/browser_boundary4.py`と`verification/test_boundary4.cjs`を参照する。

完全なPlaywright traceは大容量のため本ディレクトリへ重複保存しない。最終CIは`phase4-boundary-browser` artifactへ全セルのDOM、HTTPログ、10代表セルの画面、traceを出力する。決定的な保証層の再構築と独立checkerは統合runnerに含む。実行時間値はこの環境の測定であり、速度保証ではない。
