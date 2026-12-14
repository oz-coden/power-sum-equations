# 研究者向けデータ利用案内

## すぐに観察する

リポジトリのルートで `python pslab.py serve` を実行し、ブラウザで **http://127.0.0.1:8765/analysis/tours.html** を開く。追加のPythonパッケージ、アカウント、クラウドは不要。Chrome等のDecompressionStream対応ブラウザを使う。

10の推奨断面は既存Observatoryへhash付き表示条件を渡す。X/Y/系列・フィルタを変更し、行を選ぶと正確recordと元ファイルに戻れる。「表示条件・仮説メモを保存」は観察メモ、record ID、来歴をJSONに保存する。CSV/JSONLボタンは**抽出した全行**を出力する。保存URLをブックマークするか、JSON内viewをURLのhashへ復元できる。既存画面と数値比較コードは変更していない。

図の尺度は近似で、整数値は表・exportが正確。ヒストグラムのYは行頻度、heatmapの色はZ、scatter/lineの色は系列である。未使用のZ/Yを数学指標として読まない。図の点上限・描画不能・同座標重複・全行集計は表示下のnoticeで確認する。10条件とも点数上限による省略は0。prime-gcdには次数0でprime_gcd未定義の18行があり、描画対象外となるが、表・exportには保持される。任意変更後は再確認する。

## 推奨断面（版固定）

正確なviewとprovenanceは[view-presets.json](view-presets.json)。選択行は例であり、代表性・新規性を保証しない。

| 設定ID | Phase / dataset ID | X / Y / 系列 | 行数（抽出/全体） | 何を見るか・注意 |
|---|---|---|---|---|
| prime-gcd | 4 / `power-images-00` | `prime_gcd` / `residue_count` / `全系列` | 1,818 / 6,464 | 既知公式とgcd。素数法に限定。法が異なる点の像数は(p−1)の効果も含む。 |
| prime-power | 4 / `power-images-00` | `n` / `modulus` / `全系列` | 909 / 6,464 | 素数冪の像数。次数0は正次数公式から分離して読む。選択行から正確なimageとfiberへ逆引きできる。 |
| signed-cubes | 4 / `signed-reach` | `k` / `residue_count` / `q` | 28 / 5,460 | 法9の符号分割。同じ(k,q)はp=k−qで一意。局所飽和は大域可解性ではない。 |
| squares-difference | 4 / `constant-images-m2` | `c` / `count` / `全系列` | 51 / 1,367 | 平方差の原像数。2 mod4の欠落は既知障害。存在行のみのdatasetなので欠落行と未調査を混同しない。 |
| cubic-window | 4 / `constant-window` | `c` / `count` / `全系列` | 81 / 11,907 | 有限高さの零件を確認。count=0を含む指定定数窓。H5不発を大域非存在にしない。 |
| image-growth | 3 / `image-growth` | `H` / `distinct_constants` / `全系列` | 4 / 120 | 高さと定数像の成長。高さの包含関係があるデータであり独立標本ではない。 |
| minimum-height | 3 / `constant-fibers` | `c` / `minimum_height` / `全系列` | 142 / 3,618 | 最小高さと多重度。全非負有限箱を調査した範囲での最小高さ。述語を後付けした最小値へ読み替えない。 |
| costs | 4 / `cost-validation` | `reduction_approx` / `total_seconds` / `algorithm` | 12 / 480 | 削減率と総費用。反復が重なる。枝刈り率は高速性の保証ではない。秒・Python peak bytesは保存時の環境に依存。 |
| inverse | 4 / `inverse-validation` | `output_bits` / `inverse_seconds` / `task` | 5 / 200 | 高次数の逆問題。decision/any/all/count/minimumを分ける。実測は問題固有の下界や一方向性を証明しない。 |
| fiber-frequency | 3 / `fiber-frequency` | `fiber_size` / `constants_with_size` / `全系列` | 9 / 372 | 原像数の頻度分布。Yはその原像数を持つ定数の個数。タプルを一様に選ぶ分布とは異なる。 |

平方差はT211、素数法のgcdはT401、素数冪とfiberはT402、CRTはT403、局所到達はT405、支配条件の対照はT307を参照する。仮説H301～H306とPhase4台帳を並べ、説明済み・反証済み・未確認を区別する。境界は http://127.0.0.1:8765/analysis/boundary.html で**最終250存在・320非存在・2研究内未判定**と全3段階の根拠を確認する。主dataset `finite-boundaries` のH5初期列は後続保証に上書きしない。

## 全44データセット

各行の範囲はカタログで実際の値から再集計した。正確な全列名・JSON型・null件数・範囲・hash・原record IDは[dataset-catalogue.json](dataset-catalogue.json)。名前の似たdatasetでもPhaseを明示する。以下のpathはmanifestと実ファイルを検査したもの。

| Phase | dataset ID | 行数 | 数学的意味 | 主な範囲 |
|---|---|---|---|---|
| 3 | `power-residues` | 2,015 | 基本べき剰余の正確集合 | n=0..64, modulus=2..32 |
| 3 | `reachable-residues` | 1,890 | 符号付き局所到達集合 | n=0..64, p=0..4, q=0..4, k=0..4, modulus=4..25 |
| 3 | `constant-fibers` | 3,618 | 有限定数像と分類別原像数 | n=0..6, p=1..2, q=0..2, k=1..4, H=1..6, c=-93312..93312 |
| 3 | `finite-solvability` | 4,920 | 指定定数窓の0件を含む箱内可解性 | n=0..6, p=1..2, q=0..2, k=1..4, H=1..6, c=-20..20 |
| 3 | `image-growth` | 120 | 高さによる像集合の成長・密度 | n=0..6, p=1..2, q=0..2, k=1..4, H=1..6 |
| 3 | `fiber-frequency` | 372 | 原像数ごとの定数の頻度 | n=0..6, p=1..2, q=0..2, k=1..4, H=1..6 |
| 3 | `constant-classes` | 2,520 | 合同類別の定数・タプル数 | n=0..6, p=1..2, q=0..2, k=1..4, H=1..6, modulus=4..9 |
| 3 | `search-pruning` | 40 | 5探索方式の候補削減 | n=0..6, p=2..2, q=1..2, k=3..4, H=5..10, c=0..3 |
| 3 | `search-results` | 40 | 実解集合を含む探索の原記録 |  |
| 3 | `algorithm-performance` | 120 | 前処理・検査・保存を含む費用反復 | n=0..6, p=2..2, q=1..2, k=3..4, H=5..10, c=0..3 |
| 3 | `forward-inverse` | 635 | 別タスクごとの順逆比較 | n=1..64, p=1..3, q=0..1, k=1..3, H=4..7, c=4..1219760487635835700138573862562971820755615294131238401 |
| 3 | `forward-cost` | 585 | bit長・次数の順方向評価 | n=1..64, p=1..2, q=0..2, k=1..4, c=1..32317005589750094061403528520079554238225438164145368780493216449573087541913199822878084286333935965562337112989398735900400146250918200976708750001400648545907409992126955774320364964285575272566788037183866953642374631111676337198288075394198639462139813445415768884119990500245699337127610183817040463197425510213139186642248816756469026451829428379204572474951644229376659861147945288582110466212733358604178010870111707272195789577992760174346527047092098316920522919500994250423583229160161506745998166016215617488018606566769762565011767819784386232436843141289234946668396109004106619977392256259918212890625 |
| 3 | `accepted-map` | 46 | 保証付きPhase2マップの46レコード | n=0..6, p=0..5, q=0..2, k=0..6, H=0..8, c=-17..9 |
| 4 | `power-images-00` | 6,464 | べき剰余像・理論値・fiber（法の分割） | m=0..100, n=0..100, modulus=2..65 |
| 4 | `power-images-01` | 6,464 | べき剰余像・理論値・fiber（法の分割） | m=0..100, n=0..100, modulus=66..129 |
| 4 | `power-images-02` | 6,464 | べき剰余像・理論値・fiber（法の分割） | m=0..100, n=0..100, modulus=130..193 |
| 4 | `power-images-03` | 6,464 | べき剰余像・理論値・fiber（法の分割） | m=0..100, n=0..100, modulus=194..257 |
| 4 | `power-images-04` | 6,464 | べき剰余像・理論値・fiber（法の分割） | m=0..100, n=0..100, modulus=258..321 |
| 4 | `power-images-05` | 6,464 | べき剰余像・理論値・fiber（法の分割） | m=0..100, n=0..100, modulus=322..385 |
| 4 | `power-images-06` | 6,464 | べき剰余像・理論値・fiber（法の分割） | m=0..100, n=0..100, modulus=386..449 |
| 4 | `power-images-07` | 6,464 | べき剰余像・理論値・fiber（法の分割） | m=0..100, n=0..100, modulus=450..513 |
| 4 | `power-images-08` | 6,464 | べき剰余像・理論値・fiber（法の分割） | m=0..100, n=0..100, modulus=514..577 |
| 4 | `power-images-09` | 6,464 | べき剰余像・理論値・fiber（法の分割） | m=0..100, n=0..100, modulus=578..641 |
| 4 | `power-images-10` | 6,464 | べき剰余像・理論値・fiber（法の分割） | m=0..100, n=0..100, modulus=642..705 |
| 4 | `power-images-11` | 6,464 | べき剰余像・理論値・fiber（法の分割） | m=0..100, n=0..100, modulus=706..769 |
| 4 | `power-images-12` | 6,464 | べき剰余像・理論値・fiber（法の分割） | m=0..100, n=0..100, modulus=770..833 |
| 4 | `power-images-13` | 6,464 | べき剰余像・理論値・fiber（法の分割） | m=0..100, n=0..100, modulus=834..897 |
| 4 | `power-images-14` | 6,464 | べき剰余像・理論値・fiber（法の分割） | m=0..100, n=0..100, modulus=898..961 |
| 4 | `power-images-15` | 3,939 | べき剰余像・理論値・fiber（法の分割） | m=0..100, n=0..100, modulus=962..1000 |
| 4 | `signed-reach` | 5,460 | 指定次数・法のp/q別到達集合 | m=0..64, n=0..64, p=0..6, q=0..6, k=0..6, modulus=4..128 |
| 4 | `saturation` | 195 | 正和の局所飽和最小項数 | m=0..64, n=0..64, p=1..127, q=0..0, k=1..127, modulus=4..128 |
| 4 | `constant-images-m2` | 1,367 | 有限定数像・原像数・最小高さ・joint述語 | m=2..2, n=2..2, p=0..3, q=0..3, k=0..4, H=3..7, c=-147..147 |
| 4 | `constant-images-m3` | 3,136 | 有限定数像・原像数・最小高さ・joint述語 | m=3..3, n=3..3, p=0..3, q=0..3, k=0..4, H=3..7, c=-1029..1029 |
| 4 | `constant-images-m4` | 3,590 | 有限定数像・原像数・最小高さ・joint述語 | m=4..4, n=4..4, p=0..3, q=0..3, k=0..4, H=3..7, c=-7203..7203 |
| 4 | `constant-images-m5` | 3,829 | 有限定数像・原像数・最小高さ・joint述語 | m=5..5, n=5..5, p=0..3, q=0..3, k=0..4, H=3..7, c=-50421..50421 |
| 4 | `constant-images-m6` | 3,829 | 有限定数像・原像数・最小高さ・joint述語 | m=6..6, n=6..6, p=0..3, q=0..3, k=0..4, H=3..7, c=-352947..352947 |
| 4 | `constant-images-m7` | 3,829 | 有限定数像・原像数・最小高さ・joint述語 | m=7..7, n=7..7, p=0..3, q=0..3, k=0..4, H=3..7, c=-2470629..2470629 |
| 4 | `constant-images-m8` | 3,829 | 有限定数像・原像数・最小高さ・joint述語 | m=8..8, n=8..8, p=0..3, q=0..3, k=0..4, H=3..7, c=-17294403..17294403 |
| 4 | `constant-families` | 147 | 有限familyの像・密度・間隙・頻度 | m=2..8, n=2..8, p=0..3, q=0..3, k=0..4, H=3..7 |
| 4 | `constant-window` | 11,907 | [-40,40]における0件を含む原像数 | m=2..8, n=2..8, p=0..3, q=0..3, k=0..4, H=3..7, c=-40..40 |
| 4 | `finite-boundaries` | 572 | H5初期判定。最終保証は別の履歴層 | m=2..6, n=2..6, p=0..3, q=0..3, k=0..4, H=5..5, c=-5..5 |
| 4 | `cost-validation` | 480 | 保留Subject blockの費用比較 | m=11..64, n=11..64, p=3..3, q=0..1, k=3..4, H=3..5, c=-340282363487254643152415378700209570558..3433683820310959228731558640898 |
| 4 | `inverse-validation` | 200 | 別タスクの逆探索 | m=11..64, n=11..64, p=3..3, q=0..1, k=3..4, H=3..5, c=-340282363487254643152415378700209570558..3433683820310959228731558640898 |
| 4 | `easy-controls` | 60 | 厳密根・支配条件・相殺の容易な対照 | m=11..64, n=11..64, p=3..3, q=0..0, k=3..3, H=3..5, c=179196..3433683820310959228731558640898 |

## 列と型の読み方

[Phase3辞書](https://github.com/oz-coden/power-sum-equations/blob/main/studies/finite-search/papers/data-dictionary.md)と[Phase4辞書](https://github.com/oz-coden/power-sum-equations/blob/main/studies/finite-images/papers/data-dictionary.md)が各実験の数学的意味を定義する。カタログのobserved_json_typesは保存値を実際に調べた型で、整数を浮動小数へ変換する指定ではない。

- `m`/`n`は次数、`k=p+q`は変数総数。`H`は有限高さでnullを0へ補完しない。
- `c`、任意精度の計数・証人は十進文字列。Python int、JS BigInt等で扱う。CSV読込み時の自動数値化を無効にする。
- `count`/`side_count`/`storage_count`は異なる商の計数。述語別個数は重なる。`flag_mask_counts`をjoint条件で足す場合、空タプルの原始性未定義をFalseへ読み替えない。
- `minimum_height`と`minimum_proven_height`の条件を確認する。有限box内不発と最小性の大域証明は同じでない。
- `density_numerator`/`density_denominator`が厳密値。`density_approx`は近似。剰余環の分母M、固定窓[-40,40]の81、全タプル数を区別する。
- `implementation_sha`、`input_hash`、entryの`sha256`、`record_id`、`proof_ids`から原記録・根拠へ戻る。hashは展開後JSONLに対するもの。
- `scope`/`complete`/`guarantee_kind`を先に読み、未完了下界をexactや大域非存在にしない。保存時間は実測で環境依存。

supportだけを収録する`constant-images-*`/`constant-fibers`では行の欠落を直ちに0とみなさない。指定窓の正確0を調べる場合は`constant-window`/`finite-solvability`を使う。image pool10138行はsummaryの正確集合・fiberを復元する辞書で、条件数を増やさない。

## 自分で仮説を残す

気になる断面を絞る→元recordを選ぶ→量化条件・例外・次の検査をメモ→表示条件・仮説メモを保存する。保存結果をR3の次の課題に添え、既存仮説と衝突しないIDを後で付ける。有限の観察を証明へ自動昇格しない。発見用blockと保留block、CRT・高さ・倍率の関係も記録する。

新しいデータを追加する場合は既存manifestを上書きせず、schema・独立checker・来歴を先に確認する。百万行を一度に読む新機能は今回追加していない。既存分割ファイルを必要な単位で読み込む。
