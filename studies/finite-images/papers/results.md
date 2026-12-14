# べき剰余像・定数像と有限境界

生成ソースSHA：`c8f147b452271290dc98dd2c02b721495dee38f9`。input_hash：`7b70beff1907fa2b7e38f5fbef6ba17cbd7575cbc7027f6e2ba9626e89152be3`。同じ来歴のsummary **143329行**、31datasets、正確image pool **10138行**。以下は保存データの全件値で、未生成値を0へ補完していない。

| データセット | 行数 |
|---|---:|
| power-images-00 | 6,464 |
| power-images-01 | 6,464 |
| power-images-02 | 6,464 |
| power-images-03 | 6,464 |
| power-images-04 | 6,464 |
| power-images-05 | 6,464 |
| power-images-06 | 6,464 |
| power-images-07 | 6,464 |
| power-images-08 | 6,464 |
| power-images-09 | 6,464 |
| power-images-10 | 6,464 |
| power-images-11 | 6,464 |
| power-images-12 | 6,464 |
| power-images-13 | 6,464 |
| power-images-14 | 6,464 |
| power-images-15 | 3,939 |
| signed-reach | 5,460 |
| saturation | 195 |
| constant-images-m2 | 1,367 |
| constant-images-m3 | 3,136 |
| constant-images-m4 | 3,590 |
| constant-images-m5 | 3,829 |
| constant-images-m6 | 3,829 |
| constant-images-m7 | 3,829 |
| constant-images-m8 | 3,829 |
| constant-families | 147 |
| constant-window | 11,907 |
| finite-boundaries | 572 |
| cost-validation | 480 |
| inverse-validation | 200 |
| easy-controls | 60 |

必須m0..64,M2..512の33215セルを含み、拡張m0..100,M2..1000で100899セル、正次数部分は99900セル。これらは包含する範囲であり、足して独立件数にしない。種類数だけでなく全剰余集合と原像数を照合した。

| 生成stage | wall秒 | CPU/メモリ | 保存 |
|---|---:|---|---|
| 全剰余像 | 23.275899 | CPU 23.226389秒、最大RSS 73988 KiB | summary/pool gzip+CSV 8080519 bytes |
| 追加研究 | 7.228730 | 最大RSS 128396 KiB | 全研究データ合計9687109 bytes（manifest等除外） |

環境Python 3.12.16、Linux-6.18.64-x86_64-with-glibc2.41。stage上限180秒、出力50MB、各finite family20000候補。初期pilotは33215条件を約5.37秒で生成、約4.61秒で独立検査した後に拡張した。pilotは開発中revisionの資源判断用測定であり、正式データは上記commitから全条件を再生成・再検査したもの。

局所/大域を分けた572境界セルは、証人あり242、局所障害による大域非存在298、研究内未判定32。有限格子の極小点は大域的な極小点として扱わない。

T402の全非単元を含む種類数・fiber式と直接計算は全100899条件で一致した。素数性よりgcd構造、奇素数冪と2冪の違い、零化、CRTで説明できる。理論との不一致を新現象として採用した例はない。

m32/64、M128ではR={0,1}で、正和の飽和最小項数は127。一般上界M−1が達成される。平方差、同次のgcd層、符号交換も再現した。定数像の未生成cを全域非可解とせず、固定窓11907行では正確な箱内0も明示する。

R060の記載範囲に対する反例T410、素数公式の合成法への流用、全fiber一様性、過渡を無視した周期性、同密度と同集合の混同を反証した。仮説H401–H412のうち、6件は反証、3件は既知構造で説明、1件は特定原稿の記載への反例、1件は費用実測で支持されず、1件は未判定。H301–H306はそのまま保持した。

## 総費用の保存測定

40Subjects、各方式120反復値（各Subject3回）の全体中央値。異なるSubjectを混ぜた記述統計であり、一般的な速度順位を示さない。

| 方式 | 全体中央値秒 | 最小秒 | 最大秒 |
|---|---:|---:|---:|
| direct | 0.005798114 | 0.002263541 | 0.026965513 |
| mitm_hash | 0.004295899 | 0.002038041 | 0.016299264 |
| mitm_sort | 0.004162213 | 0.001967494 | 0.078520869 |
| modular_dfs | 0.005014107 | 0.002255909 | 0.013993948 |

同じSubjectの反復中央値で、modular_dfsが候補を減らしたのにdirectより総費用が高い例は2件。個別recordID、全反復、定義はobservations.jsonに保持する。測定揺らぎ、探索中tracemalloc、別検査固定費を含み、アルゴリズムの下界や普遍的優劣を結論しない。

[観察・仮説台帳](https://github.com/oz-coden/power-sum-equations/blob/main/foundation/papers/conjectures/phase4-hypotheses.json)、[生集計](https://github.com/oz-coden/power-sum-equations/blob/main/studies/finite-images/data/observations.json)、[通常証明](https://github.com/oz-coden/power-sum-equations/blob/main/foundation/papers/theory/phase4-propositions.md)、[対話操作](observatory-guide.md)を参照。数学的新規性、暗号学的困難性は未確定。

## 境界の追加再判定

初期の32セルを、符号・小べき差・4箱592704候補の追試・R008の既知証人の伝播で再評価した。文献による伝播までの段階では572セル中、存在250・非存在320・研究内未判定2。[更新履歴](boundary-refinement.md)と[更新判定画面](https://github.com/oz-coden/power-sum-equations/blob/main/apps/viewer/boundary.html)を参照。初期表は上書きしていない。

[後続の証明](https://github.com/oz-coden/power-sum-equations/blob/main/studies/cubic-height/papers/results.md)で2セルの存在が確定し、更新後は存在252・非存在320となる。
