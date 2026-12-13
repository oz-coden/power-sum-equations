# R3-002：研究者向け観察案内

`python analysis/serve.py`で起動し、[10条件の入口](http://127.0.0.1:8765/analysis/r3-002-tours.html)を開く。各リンクは[実在する保存view](presets.json)のdataset hash、field、filter、選択recordを持つ。表・CSV/JSONL・仮説メモは抽出全行を保持し、描画用近似・点数上限とは分離する。

| 条件ID | Dataset / 抽出 | X / Y / 色 | 観察内容 |
|---|---|---|---|
| sign-plane | signed-main、m6/M16、66行 | p / q / density_approx | 符号平面。純和8、混合7の境界 |
| nonunit-243 | signed-main、m4/M243/k2、3行 | p / residue_count / delta | 純和165、差243。非単元の寄与 |
| three-thresholds | saturation-main、420行 | tau_plus / tau_exists / modulus | 三閾値。tau_allは表で確認 |
| quartic | saturation-main、m4、30行 | modulus / tau_plus / tau_all | 四乗の特別な15。2冪以外も含む |
| crt-eight | signed-main、m6/M8/k8、9行 | p / density_approx / residue_count | 法72の成分1 |
| crt-nine | signed-main、m6/M9/k8、9行 | p / density_approx / residue_count | 法72の成分2 |
| crt-72 | signed-main、m6/M72/k8、9行 | p / density_approx / residue_count | 同じp,qで成分密度の積 |
| square-exception | signed-main、m4/M8/k2、3行 | p / residue_count / delta | 同じ個数の異なる集合とP05拡張の反例 |
| scout-63 | signed-scout、m6/M63/k4、5行 | p / residue_count / delta | 限定窓での比較。閾値は未計算 |
| zero-control | signed-zero、M27、66行 | p / q / residue_count | singletonの要素はp−q。零追加の単調性の対象外 |

計620抽出行は表示条件間の重複を含む。いずれも2500点の上限内。軸を変更すれば別の欠損・対数除外・座標の重なりが起こり得るので図下の表示を読む。420点の閾値図は同じ座標に多数のfamilyが重なるため、その見かけの点数をfamily数としない。

表や点を選ぶと、正確な元recordと、その次数・法に束縛された像/fiber/full frontierを表示する。例えば`R32T-256-32`は(128,127,128)であり、k≤10のsigned-mainだけから最小閾値を推定したものではない。`R32S-main-8-4-1-1`は差集合{0,1,7}、`R32S-main-8-4-2-0`は和集合{0,1,2}。同じ3種類でも別集合である。

ブラウザは全4表のSubject被覆、873 profile、正確なR・符号集合・完全frontierを表示前に再計算する。法≤256・次数≤32の限定剰余計算で、中間積は256²未満のためNumberでも厳密。任意精度の一般整数探索の保証とは別。保存CSVとの全件一致はCLI checkerが検査する。hash検査は転送整合性であり、数学的意味検証・生成者認証の代用ではない。

未検証snapshotは表示・export・観察保存に使わない。異常な入力・欠落表・意味不一致では古い表/図/詳細/リンクを消し保存を停止する。正常データへの再読込みで復旧する。元の共通rendererおよびR3-001の契約・画面は変更していない。

仮説メモは「表示条件・仮説メモを保存」から持ち出す。record ID、来歴、検証範囲が付く。観察は未証明のまま保存し、有限支持を無限域の証明や新規性へ読み替えない。
