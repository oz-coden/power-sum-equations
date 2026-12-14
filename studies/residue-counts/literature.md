# 合同式の計数、加法的エネルギー、平衡化との関係

2026年12月14日確認。ここでの比較は下記の版と箇所に限る。既存の一般定理から容易に従う部分と、べき乗写像に合わせて算術的に導いた部分を区別する。

## どの解数を数えてきたか

- S. Li, Y. Ouyang, [Counting the solutions of $\lambda_1 x_1^{k_1}+\cdots+\lambda_t x_t^{k_t}\equiv c\pmod n$](https://doi.org/10.1016/j.jnt.2017.10.017), *Journal of Number Theory* 187 (2018), 41–65。出版社の要旨を確認。係数と各項の次数を許し、一部の座標を単元に制約できる合同式の解数 $N_J(Q;c,n)$ を扱う。本稿の B は係数を $\pm1$、次数を共通、$J=\varnothing$ とした場合。個々の目標について数える問題自体は既存である。R では異なる根を同じべき剰余にまとめるため重みが変わる。
- I. N. Baoulina, [On a class of diagonal equations over finite fields](https://arxiv.org/pdf/1602.01807v2), §1、式 (1)–(2) とその直後の平方の公式を確認。有限体上の対角方程式の解数を Gauss 和・Jacobi 和で調べる系譜に属する。標数 $\ell$ の拡大体と本稿の環 $\mathbb Z/\ell^a\mathbb Z$ は $a>1$ で異なる。

## どこまでが標準的か

- T. Schoen, I. D. Shkredov, [Higher moments of convolutions](https://arxiv.org/pdf/1110.2986v3), §§1–2、特に式 (1)–(6) と直後の $T_k,E_k$ の定義を確認。[P2](mathematics.md) の R の二乗和は $T_k(R)$。2項の差の $r$ 乗和は同論文の $E_r(R)$。符号を変えても二乗和が等しいことは畳み込みと反転から従う。フーリエ変換の指数の符号は本稿と逆で、絶対値には影響しない。
- T. Juškevičius, V. Kurauskas, [On Littlewood–Offord problem for arbitrary distributions](https://arxiv.org/pdf/1912.08770v2), Lemma 1、Corollary 1、§2 の式 (3) と等号の議論を確認。系の記述は実ベクトルであり、証明冒頭には可換群の可算部分集合に値を取る場合への言及がある。半分ずつの衝突確率で抑える議論を有限群の同一分布の符号和に適用できる。P3 の整数次モーメントも複数コピーの差ベクトルに帰着するため、最大化不等式だけを新規な結果と位置付けない。
- T. Keleti, M. N. Kolountzakis, [On the determination of sets by their triple correlation in finite cyclic groups](https://arxiv.org/pdf/math/0603415v1), §2、特に Corollary 2.12(ii) を確認。有理値関数のフーリエ台上の加法性から位相を延長するという点で P3 の式 (1) と関係する。奇素数冪の延長原理には既存結果がある。本稿では最大値との同点からも三乗和の同点からも使える具体的な判定のため、奇素数冪では倍加と係数比較、2冪では位数の異なる指標間の整合性を直接調べた。同論文の奇素数冪の系を2冪に適用していない。
- P. Garrett, [Abstract Algebra, Ch. 20, Cyclotomic III](https://www-users.cse.umn.edu/~garrett/m/algebra/notes_2023-24/20.pdf), 2023–24 版、§§1–2 の円分多項式の既約性と共役の記述を確認。[T1](equality.md) の体の次数と係数比較で用いる既知定理である。

## 既存の研究資料との接続

以下はリポジトリの基準版に固定した参照である。各リンク先の命題と仮定を確認した。

- [単元群、付値別逆像、CRT、次数の周期 T401–T404](https://github.com/oz-coden/power-sum-equations/blob/e762e1a26eeb31cbbc751e682aa2fdb12aaa0924/foundation/papers/theory/phase4-propositions.md) が P1 の1項の入力を与える。[符号反転の条件](https://github.com/oz-coden/power-sum-equations/blob/e762e1a26eeb31cbbc751e682aa2fdb12aaa0924/studies/residue-survey/papers/mathematics.md) は像自体の対称性を扱う。T1 は分布の平行移動も許すため $-1$ が像にない場合にも同点が起こる。
- [固定符号の飽和と CRT](https://github.com/oz-coden/power-sum-equations/blob/e762e1a26eeb31cbbc751e682aa2fdb12aaa0924/studies/saturation/papers/mathematics.md)、[格子点の衝突](https://github.com/oz-coden/power-sum-equations/blob/e762e1a26eeb31cbbc751e682aa2fdb12aaa0924/studies/collisions/papers/mathematics.md)、[位数3と離散凹性](https://github.com/oz-coden/power-sum-equations/blob/e762e1a26eeb31cbbc751e682aa2fdb12aaa0924/studies/discrete-concavity/mathematics.md) は到達集合や格子点を数える。同じ格子点に至る順序付きの選び方は複数あるため、その格子点数を R の解数として使えない。
- [原始性の有限状態と相殺 T111、T107](https://github.com/oz-coden/power-sum-equations/blob/e762e1a26eeb31cbbc751e682aa2fdb12aaa0924/foundation/papers/theory/phase1-propositions.md)、[有限探索の枝刈り](https://github.com/oz-coden/power-sum-equations/blob/e762e1a26eeb31cbbc751e682aa2fdb12aaa0924/foundation/papers/theory/phase3-propositions.md)、[原像と探索費用](https://github.com/oz-coden/power-sum-equations/blob/e762e1a26eeb31cbbc751e682aa2fdb12aaa0924/studies/finite-images/papers/complexity-and-search.md) を踏まえ、[条件付き計数と候補数](search.md)では目標の抽出分布を明示した。

本稿で独自に導出した中心部分は、両モデルでの平行移動と極値の等号を結ぶ **T1 の素数冪別の必要十分条件** である。関連文献の全証明の再検証、同等の分類の網羅的な調査、新規性や優先権の確定はしていない。
