# 研究者向け：データを観察する

```sh
python pslab.py serve
```

[Phase 4画面](http://127.0.0.1:8765/analysis/?phase=4)を開く。Python以外のruntime依存、アカウント、ビルドは不要。現行Chrome/Edge/Firefox等のBigInt・DecompressionStream対応ブラウザを使用する。別portは`--port 8766`。サーバはloopbackに限定する。

最初のpower-images-00はM2..65。標準表示はmodulus_kind=prime_power、X=n、Y=modulus、色=residue_countのヒートマップで、909点を省略なく表示する。degree100までの偶奇・gcdの縞や2冪/奇素数冪の違いを観察できる。表の行/点を選ぶと、検証したimage poolを必要な時だけ読み込み、正確集合と全fiberを表示する。

| 観察 | 操作 |
|---|---|
| 素数法のgcd構造 | power-images-00、modulus_kind=prime、modulus=7、X=n、Y=residue_count、線グラフ |
| 単元と非単元の違い | 同表M9,n2の詳細。zero_fiberとunit/nonunit像数を比較 |
| 全条件の正確な頻度 | 条件をreset、頻度分布、X=residue_count。6464行すべてから集計 |
| 保留法 | power-images-08以降でM513以上を選び、blockを確認 |
| 符号分割 | signed-reachでn6,M7,k1を選び、p/qと正確residuesを比較 |
| 飽和の極値 | saturationでn32,M128、minimum_positive_terms=127を確認 |
| 平方差の空白 | constant-images-m2でp1,q1,H7、X=c、Y=count。2 mod4の欠落とc0の原像数 |
| 正確0と未判定 | finite-boundariesでglobal_existenceとlocal_obstruction_moduliを詳細確認 |
| 費用と削減 | cost-validationでn/p/q/Hを固定、X=repeat、Y=total_seconds、系列algorithm |
| 高次数の容易な族 | easy-controls、greedy_seconds/root_secondsと支配条件を確認 |

軸、対数、系列、厳密数値ソート、cのBigInt範囲、全文検索、表paging、CSV/JSONL抽出を使える。「表示条件・仮説メモを保存」は来歴/hash/抽出recordIDとメモをJSONへ保存する。URL hashで表示条件を復元できる。既存監査済みの数値比較・0/underflow/overflow区別は変更していない。

保存した[初期操作例](https://github.com/oz-coden/power-sum-equations/blob/main/archive/evidence/phase4/browser/residue-observation.json)のviewをURL hashへencodeして復元できる。実ブラウザで同じ操作と復元を検証済み。[ヒートマップ](https://github.com/oz-coden/power-sum-equations/blob/main/archive/evidence/phase4/browser/residue-heatmap.png)、[平方差](https://github.com/oz-coden/power-sum-equations/blob/main/archive/evidence/phase4/browser/square-difference.png)も参照。画像は全データの代わりではなく、操作例である。

各ブロックは最大6464行を一度に読む。正確頻度は全抽出行から集計し、点の描画上限2500は別に明示する。全分布の代わりに先頭点を標本として扱わない。広い表ではmodulus_kind、n、modulus等で絞る。上限省略0を確認すれば選択した範囲を全点表示できる。非標本の完全列挙でseedは抽出に使用していない。

画像/数値から興味を持った対象は、元行のc・Subject・高さ・proofID・dataset hashを確認して仮説メモへ保存する。密度・解数・局所到達率・総費用は異なる指標なので混合しない。m=0は別設定として観察する。

現データはgzip合計約10MBのため、16法ブロックと7次数familyの分割読込みで足りる。全100899セルの一枚描画やGB級のstreamingは未対応。Parquet/DuckDB導入は保留し、大整数をDOUBLEへ暗黙変換する新経路を増やさない。

[境界の更新判定画面](http://127.0.0.1:8765/analysis/boundary.html)は、初期572セルへ32件の判定履歴を重ねる。次数・定数を変えてp/q断面を表示し、H5内個数と現在の大域存在保証を区別する。証人の巨大整数はBigIntで再検算し、各セルから元のObservatory行へ移動できる。未判定2は研究内の状態である。

境界画面はセルごとに3段階の状態、初期のH5証人、有限追試の不発、文献元証人と変換を表示する。正常な全入力を検証した後にだけ判定を表示し、失敗時は表・履歴・リンクを消して再読込みを案内する。[検証範囲と保証追跡](guarantee-tracing.md)を参照。
