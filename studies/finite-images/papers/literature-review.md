# 先行研究との照合

新規文献R054–R060を既存53件へ追記した。主張C103–C120、通常証明T401–T411、外部既知結果K401–K403を分離し、既存台帳の行を保持した。原資料全文を全て再証明したとは扱わない。

| 文献 | 確認した内容 | 本研究の適用 |
|---|---|---|
| R054 Mathlib UnitsCyclic | 奇素数冪の巡回単元群、2冪の±1/5構造と次数 | T401/T402/T404/T407。宣言・説明を読んだがmathlib全体を再buildしていない |
| R055 Mathlib ZMod.Basic | coprime仮定を持つchineseRemainderの環同型 | T403。非互いに素な法の独立性は与えない |
| R056 Bakšys/Koutsoukou-Argyraki, AFP2022 | Cauchy_Davenport theoremの非空・有限・素数の仮定、公式theory source | T406。Isabelle sessionは未再build |
| R057 Lee/Rudnicki2002 | Dicksonの補題の形式化、有限基底 | T409は2次元を直接証明。Mizar全体の再検証ではない |
| R058 Demiroğlu Karabulut2019 | 有限環のWaring問題、著者preprintの導入・選択した結果 | 局所飽和研究には先行研究がある。整数のWaringと有限環を区別 |
| R059 Podestá/Videla2023 | 局所環のWaring数、Cayley graph、§1/4/5の選択した定理 | gcd(k,\|R\|)=1等の条件があり、本データ全域へ公式を適用しない |
| R060 Mathar2017 | §2.2/2.3/2.5、Theorem8、Conjecture6式29 | 像の乗法性は既知。式29の記載範囲に有限反例T410 |

R058は著者の公開文献一覧とDOIを照合し、2017年arXiv版と2019年掲載版の頁差を記録した。R059は著者preprint、出版社、機関repositoryの書誌を照合した。R060はOEISで公開された著者原稿であり、査読論文として扱わない。

R060取得PDF SHA-256は`069d6b86c5b2177a394ccbe01a14e5d316d95a3c875be6a59da7b0fc6f53965c`。p11を画像で確認した。全べき写像の過渡長と集合の周期を区別する必要もある。後続訂正・同じ反例の既知性について網羅的な調査を完了していない。

剰余種類数の列挙、群構造、CRT、Cauchy–Davenport、有限群Waring、DAG、AI支援自体に新規性を主張しない。現段階の貢献は、定義を揃えた完全データ、厳密fiber、反例・仮定の追跡、独立検査、人間による観察の再現性にある。新規性を評価する次段階では、特定の命題・アルゴリズム・データ範囲ごとに追加比較する。
