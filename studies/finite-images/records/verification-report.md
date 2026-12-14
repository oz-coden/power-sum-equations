# Phase 4自己検証報告

> 当時の検査範囲と結果を記録した資料。現在の実行方法は[再現手順](https://github.com/oz-coden/power-sum-equations/blob/main/guides/reproduction.md)を参照。

判定は**READY（独立監査への提出）**。これは実装担当者の自己検証であり独立監査ではない。Phase 4のmainマージと大規模探索は許可する判定に含まない。

主データ生成SHAは`c8f147b452271290dc98dd2c02b721495dee38f9`、境界の有限追試は`36f93acf995107a3dc80f5bcf9e1bd1f4ee60bf6`、文献からの最終判定生成は`fc9ee245724d062912b9923930f23414aff98695`。各データは対応するrevisionとsource/input hashへ束縛される。ローカル自己検証JSONのhead_shaは検査時のブランチHEADで、未コミットの成果物・最終文言調整は別に入力hashへ記録する。最終PRのCIは提出HEADそのものを検査し、そのreportをartifactに保存する。

[自己検証JSON.gz](https://github.com/oz-coden/power-sum-equations/blob/main/archive/evidence/phase4/self-verification.json.gz)にコマンド、結果、環境、旧工程の詳細を保存した。展開は`gzip -dc verification/evidence/phase4/self-verification.json.gz`。性能測定は保存済みmanifest/行の値であり、CIの速度閾値ではない。

| 検査 | 結果 |
|---|---|
| 旧統合 | 19工程PASS、既知27レコード、48完全箱、5探索方式、保存証明書等 |
| unittest | 既存70＋新規13、すべてPASS |
| JS | 既存16群＋Phase4の5群、すべてPASS |
| 全剰余の独立算術 | 100899セル、必須33215を含む全像/fiber一致、理論差0 |
| 追加データの独立replay | 全143329行、5460局所条件、147有限families、23409定数像行、572境界、480費用行、200逆task、60容易対照 |
| 通常証明・DAG | T401–T411、既存44命題保持、全55命題、全184ノード非循環、文献60・主張120 |
| 保護対象 | 監査済み216ファイルの内容不変、既存台帳prefix一致 |
| Lean4.19.0 | 既存19＋追加5の有限補助命題。新規5件は公理依存なし |
| Z3 | 既存3モデル再現 |
| 画面 | 実HTTP/Chromium136で10操作契約PASS、page error0。旧Phase3画面もPASS |

追加Leanは法8/9の平方fiber、法4の早すぎる周期化の反例、R060式29境界の有限反例を検査する。一般群公式、T401–T409全体、Python生成器/画面全体を形式証明したとは扱わない。通常証明・独立算術・形式有限検査を分離する。

独立側はpowersum/生成器をimportせず、全基数modular pow、boolean到達配列、整数の反復乗算、独立の5述語、商代表と最小値を使用する。費用の全解数を別replayし、早期終了taskには証人のみの保証を付ける。タイミングの真値を再現可能な定数とはみなさない。

[実ブラウザ報告](https://github.com/oz-coden/power-sum-equations/blob/main/archive/evidence/phase4/browser/browser-report.json)には実測起動時間、操作、終了時JS heapを記録する。heapは全実行のpeakを意味しない。スクリーンショットはPhase4の実データで生成し、hash付の保存表示条件も添付した。描画上限と全行集計を別に検査した。

再現：

```sh
python -m pip install -r requirements-validation.txt
# Lean 4.19.0 と正式 CFF1.2.0 schema.json を用意する
POWERSUM_LEAN=/path/to/lean python verification/run_phase4.py \
  --cff-schema /path/to/cff-schema.json --output /tmp/phase4-report.json
python verification/browser_phase4.py --browser-executable /path/to/chromium \
  --output /tmp/phase4-browser
python -m verification.phase4_dependencies T402
```

GitHub Actionsは同じ統合runnerを実行し、最終HEADのreportをartifactへ保存する。ブラウザと非決定的なベンチマーク再生成は通常CIの外に分離した。

P0必須研究成果は実施済み。P1は100899条件、全fiber式、有限境界、H306保留block、順逆対照、仮説来歴、分割表示を実施した。P2の一般65次以上、百万条件、GPU等、大規模未知解探索、暗号的困難性、新規性の確定は保留。実験の規模に関する[限界](https://github.com/oz-coden/power-sum-equations/blob/main/studies/finite-images/papers/limitations.md)を参照。

## 境界の追試と文献からの伝播

生成revision `36f93ac`の4箱592704候補を完全探索・独立replayし、別の既知R008証人とその負側への2³追加を厳密再検算した。最終572セルは存在250・非存在320・研究内未判定2。追加2工程を統合し、全28工程（既存19＋Phase4の9）で検査する。primaryデータrevisionと追試・文献判定のrevisionは別々に保持する。
