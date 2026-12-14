# Phase 4データ辞書

[manifest](https://github.com/oz-coden/power-sum-equations/blob/main/studies/finite-images/data/manifest.json)はschema4。Phase 3のmanifestは変更していない。各entryはid、JSONL.gz/CSV.gzの相対path、列集合、行数、圧縮/展開bytes、展開後JSONL SHA-256を持つ。全summary行にimplementation_shaとinput_hashを明示し、manifestとの等値を検査する。input_hashはspecificationとsource_hashesのcanonical JSONへ束縛される。生成revisionのgit blobと現行の実験ソースも照合する。

| family | 対象・主要列 |
|---|---|
| power-images-00..15 | m0..100,M2..1000。n=m、factorization、modulus_kind、residue_count/theory_count/difference、unit/nonunit入力/像数、zero_fiber、fiber_min/max、prime_gcd、eventual_start/function_period、image_id |
| power-image-pool-00..15 | summaryから参照される正確residuesとfibers。同一法で全fiber表が同じものだけ共用。単なる種類数一致では共用しない |
| signed-reach | 指定15次数×13法×p+q≤6。正確residues、密度分子/分母、full、negation_invariant、素数法の加法下界 |
| saturation | 同じ195組。正和が全剰余になる正確最小項数。m0はnullと理由 |
| constant-images-m2..m8 | 147有限familyの実際のsupport。cごとのordered/side/storage数、最小高さと証人、5述語のjoint bitmask頻度 |
| constant-families | supportの種類数、最小/最大c、最大の間隙、固定[-40,40]内密度、原像数の頻度分布、c0のgcd層 |
| constant-window | 同じfamilyの各c∈[-40,40]。正確0を含む。no_in_boxは大域非存在ではない |
| finite-boundaries | m2/3/4/6、p/q≤3,k≤4、c−5..5,H5。箱の解数、局所障害の法、global_existence=yes/no/unknown、有限格子の極小点 |
| cost-validation | 40Subjects×4方式×3反復。候補数、検査数、排除数、時間内訳、探索peakメモリ、適用moduli、Subject |
| inverse-validation | 40Subjects×5別task。完全性、上下界、実際のresult、元入力復元と任意原像の区別 |
| easy-controls | m11..64の選択10次数×H3/5×3反復。支配条件によるmultiset復元、単項厳密根、相殺による元入力の識別不能性 |

主表143329行とは別に、image pool10138行を保存する。poolは別の数学条件を増やさず、正確集合・原像数の辞書である。データ件数へ二重計上しない。

m/n,p,q,H,法、mask等の小さな有界整数はJSON number。c、原像数、解数、候補数、証人基数等の一般に大きくなる厳密値は十進文字列。density_approx、時間・描画座標は近似値で、分子/分母や厳密値を置換しない。PythonintまたはJSBigInt等で読む。CSVの型推測を無効化し大整数列を文字列としてimportする。

原像数のfrequencyは「同じ原像数を持つ異なるcの個数」。タプル一様抽出で得るc分布とは異なる。固定区間密度の分母81、剰余密度の分母M、全タプル候補(H+1)^kを区別する。最大間隙はsupportの隣接値間の欠落整数数で、外側の無限区間を含まない。最大長0の端点は空区間を表し得る。

bitmaskのbit0..4はnonzero、primitive、nontrivial、cancellation_reduced、indecomposableが**Trueであること**。空タプルのprimitive/heightは未定義で、bitが0であることからFalseと再定義しない。空はk=0と高さnullで識別する。複数bit条件の頻度はmaskを選んで足す。述語ごとの個数を単純に引く操作は重複を生む。

global_existence=noは明示された法で不可能と検証された場合のみ。unknownは本研究の研究内で未判定であり、文献上の未解決を意味しない。見つかった有限証人は大域存在を保証するが、有限極小点は大域極小点とは限らない。

observations.jsonと仮説台帳はentryのhash・selector・recordIDを保持する別の研究成果。性能の反復値は実測であり厳密な算術値とは異なる。nullは未定義/未判定であり0へ補完しない。

初期finite-boundaries表は指定法とH5による判定を固定する。`boundary-refinement.json`は符号・T411・H7/20の追試、`boundary-final-assessment.json`はR008の証人伝播による次の判定層。31datasets/143329行へ二重計上せず、元recordIDと親hashで結ぶ。現在の全体保証は250存在・320非存在・2研究内未判定であり、専用画面で確認する。
