# R3-001 — 広域実験数学：周期・fiber・符号分割

R4-001確定後の個別継続研究。研究基盤の再設計ではなく、既存Phase 3・4の観察から規則と反例を取り出し、予算内の新規データ・通常証明・観察条件へ接続する。

R4-001はPR #7の[独立PASS](https://github.com/oz-coden/power-sum-equations/pull/7#issuecomment-7618618540)、指定HEAD/treeとpush/PR CI成功を確認してマージした。確定SHAは`a9af8652f05c83cfdb0f2adc6d067745c44ef304`、treeは監査対象と同じ`02753e15abc07a4c25a76518a917acd50bda426a`。指定572セルの252存在・320非存在、最小高さ34、H34の全6解と旧履歴を保持する。

## 数学的な結果

| ID | 主張・説明 | 検証・位置付け |
|---|---|---|
| P01 | 正次数のべき剰余像数・像集合・fiber multisetの最小最終周期はλ(M)、最初の周期次数は最大素因数指数A | 旧資料から導出、生成前の通常証明、保留側を含む有限補助検査。文献新規性は未確認 |
| P02 | 符号対称性は−1が単元m乗像に入ることと同値。そのとき同一総項数の全符号分割は集合ごと一致 | 既知群構造の特殊化 |
| P03 | 正和の局所飽和閾値は素数冪成分の閾値の最大 | CRTと零追加の組合せ |
| P04 | fiberの一様性は各付値層のfiberが零fiberと等しいことに同値 | T402/T403の組合せ |
| P05 | 平方・法2^aでは差と正和の像数差が2^(a−2)−1 | 実験後の通常証明。旧法128の増加31を説明 |
| P06 | m≥a、gcd(m,2·3^(a−1))=2なら法3^aの像は0と1 mod3のcoset | 実験後の説明。次数4・法81の81対55、増加26を説明 |

[P01～P04の通常証明](mathematics.md)、[P05・P06と適用外の境界](mathematics-addendum.md)、[局所依存索引](result-registry.json)、[生成前の仮説固定](hypothesis-freeze.json)を参照する。6件を6件の新規定理とは呼ばない。一般形式証明、人間専門家査読、文献新規性、優先権は未確認。

「一様fiberなら全単射」「零fiberは常に最大」「同じ密度なら同じ到達集合」という一般化を反例で棄却した。例えば平方・法4では和{0,1,2}と差{0,1,3}が同じ3種類でも異なる。旧資料で既に見つけた反例と、新規保留行による再確認を分ける。

## 実際の実験

| 対象 | 条件・主行数 |
|---|---:|
| 既存べき剰余 | 100899条件を分析、正次数99900・次数0が999 |
| 既存符号付き像・飽和 | 5460行・195行 |
| 新規べき剰余 | 法1001～1400、次数1～100、40000条件 |
| 新規符号分割 | 120 family、総項数0～10の全分割、7920行 |
| 新規正和飽和 | 120行、うち正次数108・次数0の非飽和12 |
| 新規主データ合計 | 10 datasets、48040行 |
| 正確image/fiber補助辞書 | 55行、主条件へ重複計上しない |

候補の法1401～1500は事前の総50000行配分から外し、未実施として明記する。全候補50000べき剰余条件を完遂したという報告ではない。

最初の1000条件を生成・独立検査し、余裕1.5倍と符号実験分を含む推計52.18秒で55秒のゲートを通過した。校正を含む新規生成＋全件独立検査の実wallは25.60秒。生成3.84秒、独立本検査20.84秒。独立検査は48,020,000回の基数modular powと別の集合畳込みを用いる。最大worker RSSは119616 KiB（約116.8 MiB）。workerへ512MiBのアドレス空間上限を設定し、保存は50,000,000 bytes以内、実データ一式は約1.71 MB。単発実測であり、一般性能優位の主張ではない。

[事前計画](protocol.md)、[入力仕様](../../experiments/r3_001-spec.json)、[主manifest](../../datasets/r3-001/manifest.json)、[校正](../../datasets/r3-001/calibration.json)、[実行記録](../../datasets/r3-001/execution.json)、[全件独立検証](../../datasets/r3-001/independent-verification.json)。正式生成ソースは`a7fde6b26f062eee208cb0e0a148f018060fe48e`で、データをcommitする前のソースへ束縛している。

## 観察された構造と残る課題

旧資料では一様・非全単射が899条件、零以外のfiberの方が大きい例が59177条件。新規発見側25500条件／保留側14500条件のうち、一様・非全単射は127／96、偶次数の符号対称は1360／796だった。新規符号分割には、同じ密度で集合が異なる正次数・非交換の組が712組ある。いずれも異なる条件の数学的独立性を意味しない。

単元群の同型型311 familyをまとめて198発見用／113保留用へ事前分割した。同型の単元群、同じ法の次数・符号分割が両側へ漏れない一方、CRT因子、周期、既存の類似条件は依存する。乱数行分割による独立性の主張はしない。P01～P04は生成前に固定し、P05/P06は両blockのデータを見た後の説明として扱う。

一般の符号分割増加量を分類する式（O01）、素数冪における鋭い飽和式（O02）は未確定。次はP06のcoset条件を外した次数4/6と3冪法、およびP05の平方以外の2冪法で、適用外の反例を事前固定した小さなfamilyへ分けて研究する。50,000条件や法の上限を自動延長しない。

[旧Phase 3分析](phase3-analysis.json)、[旧Phase 4分析](existing-analysis.json)、[新規発見・保留集計](findings.json)。Phase 3では120有限familyの原像総数とfrequencyの重み付き総数、360合同類分割、90高さ包含、Phase 4との1170共通到達像を照合した。support表と0件を含む固定窓を区別している。

## データを観察する

```sh
python analysis/serve.py
# http://127.0.0.1:8765/analysis/r3-001-tours.html
```

[8表示条件の入口](../../analysis/r3-001-tours.html)から既存Observatoryの描画・比較・export・メモ機能を利用する。元のapp.jsはbyte不変で、hash固定したrendererのデータroot/contractだけを新しい入口で設定する。全面的なUI刷新は行っていない。

[データ辞書](data-dictionary.json)、[表示条件JSON](presets.json)、[データ利用詳細](data-guide.md)。各画面のrawリンクはgzip元データへ戻り、選択record IDと生成来歴を保持する。抽出全行と描画を分け、saturationの次数0・12行は表/exportに残して描画対象外と表示する。既存の[10表示条件](../../analysis/tours.html)と[旧版・現在版R4境界](../../analysis/r4-001.html)も保持する。

![全100次数の像数とfiber](figures/period-and-fibers.png)

法1024の全100次数であり、最終周期256の全周期を見せた図ではない。

![固定総項数の符号分割](figures/sign-splits.png)

全ての宣言した符号分割を描いた。次数4・法81の中央の点はP06の全剰余到達に対応する。

![正次数の局所飽和](figures/saturation.png)

全108正次数family。次数0の12行は閾値を持たず、この図へ0として加えていない。

## R4-L01と保全

`solutions.height`と`solutions.subject.height`の一致をPython・JSで検査する。反例は複製と関連hashを再束縛したまま実ブラウザで拒否される。旧4数学JSON・保証層・証拠は全てbyte不変で、数学的結論は変わらない。

生成sourceに含まれるvalidatorを変更したため、旧生成SHAを書き換えず、[L01検証改訂receipt](r4-l01-amendment.json)で元source、元snapshot、現在validatorのcommit/hashを区別する。旧guardは緩和せず、既存43工程を保持する。56命題・121主張・66文献・186宣言ノードは元台帳で不変。今回の6説明は別の局所索引へ追加した。R1/R2/R4/R5/R6を停止・変更するものではない。

## 再現と評価範囲

生成・保存検証の元Gitオブジェクトは[内容アドレス付きsource archive](../../verification/evidence/r3-001/source-objects.json.gz)へ保存した。配布branchは受入mainを親に持ち、これらのローカル生成commitをGitHub上の別commitへ付け替えない。fresh cloneでは最初に次を実行する。35個のcommit/tree/旧blobを検算してlocal object storeへ戻し、参照やbranchは変更しない。現在checkoutと受入mainが持つ不変blobを再利用するため、リポジトリ全体の複製ではない。

```sh
python verification/import_r3_001_history.py
```

```sh
python experiments/r3_001_existing.py
python experiments/r3_001_phase3.py
python verification/r3_001_checker.py --data datasets/r3-001
python -m unittest verification.test_r3_001 -v
node verification/test_r3_001.cjs
python -m verification.r3_001_assets
```

正式再生成はソースcommitと一致したcheckoutで`python experiments/run_r3_001.py`を実行する。保存先`datasets/r3-001/`を置換するため、配布データの再現は別checkoutで行う。生成SHA、入力hash、データhash、計測値を別々に比較する。校正と単発計測は同じ数値の再現を要求するものではない。

統合検証は`python verification/run_r3_001.py --cff-schema <official-CFF-1.2.0-schema> --output <report.json>`。実HTTPブラウザ検証は`verification/browser_r3_001.py`で、既存CIと同じpinned Chromiumを用いる。最終HEAD・tree・PR・CIの情報は自己参照commitを避けてPR本文へ記録する。自己検証と独立確認は区別する。
