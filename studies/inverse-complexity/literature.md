# 先行研究と本稿の範囲

2026年12月14日確認。特に根の範囲、項数の符号化、存在と構成の違いに注意した。以下の箇所を参照した範囲での比較である。

## 既存の計算量研究から引き継いだもの

- [有限探索の初期研究](https://github.com/oz-coden/power-sum-equations/blob/936517d58c30b99e16aee4aaf09b017257da32c3/studies/finite-search/papers/complexity-and-cryptography.md) は固定入力の次数比較と順方向の585測定を記録し、[T305–T307](https://github.com/oz-coden/power-sum-equations/blob/936517d58c30b99e16aee4aaf09b017257da32c3/foundation/papers/theory/phase3-propositions.md) は有限探索、最小高さ、支配条件下の正和を扱った。命題 A は符号付きの差に対象を変え、相殺で増える個数と最小高さも導く。
- [有限像の探索費用](https://github.com/oz-coden/power-sum-equations/blob/936517d58c30b99e16aee4aaf09b017257da32c3/studies/finite-images/papers/complexity-and-search.md) は40条件の4方式比較で、候補数の減少と総時間の短縮を区別した。本稿は整数の計数と一解を分け、同じ準備を複数目標で使う場合を測った。[T401–T403](https://github.com/oz-coden/power-sum-equations/blob/936517d58c30b99e16aee4aaf09b017257da32c3/foundation/papers/theory/phase4-propositions.md) の単元群、付値層、CRT を局所試行回数に適用した。
- [解数分布 P2–P3](https://github.com/oz-coden/power-sum-equations/blob/936517d58c30b99e16aee4aaf09b017257da32c3/studies/residue-counts/mathematics.md) と [P5](https://github.com/oz-coden/power-sum-equations/blob/936517d58c30b99e16aee4aaf09b017257da32c3/studies/residue-counts/search.md) は二乗和不変、偶数項での極値、箱の候補数、一様入力の復元率を与えた。本稿の命題 C は再抽出の停止時刻を調べる。2回以内の成功率の比較は既存の三乗和不等式の系である。
- [三次方程式の最小高さ](https://github.com/oz-coden/power-sum-equations/blob/936517d58c30b99e16aee4aaf09b017257da32c3/studies/cubic-height/papers/mathematics.md) の既知例を同一出力の比較に使う。

## 困難性と容易な領域

- K. L. Manders, L. Adleman, [NP-Complete decision problems for binary quadratics](https://doi.org/10.1016/0022-0000(78)90044-2), JCSS 16 (1978), 168–184。出版社要旨で二次項と一次項を持つ判定問題および平方合同への応用を確認。上限・分解付きの正確な文言は D. Angluin, [Lecture Notes on the Complexity of Some Problems in Number Theory](https://www.cs.umd.edu/~jkatz/crypto/f04/downloads/angluin-yale-tr243.pdf), Yale TR 243 (1982, 2001年組版), §23, Theorem 57 の問題文と 3SAT からの帰着を参照。$0\le x\le H$ が重要となる。
- E. Jeřábek, [Division by zero](https://arxiv.org/pdf/1604.07309v3), Theorem 3.1 と直後の注記。二進の $a,b$ と $x^2+ay=b$ の形を確認した。[§5](mathematics.md) ではこの形から短い帰着も示した。
- C. E. van de Woestijne, [Deterministic equation solving over finite fields](https://math.leidenuniv.nl/scripties/Woestijne.pdf), Leiden 博士論文 (2006), Theorems 5.1, 6.3 と §6.4 の証明末尾。有限体で非零係数、非零目標、次数と同数の項の構成に対し、次数の**値**と体の位数の対数について多項式時間。本稿は素数法で次数を像の指数に縮め、余った座標に零を入れた。
- M. Bakšys, A. Koutsoukou-Argyraki, [Kneser's Theorem and the Cauchy–Davenport Theorem](https://isa-afp.org/entries/Kneser_Cauchy_Davenport.html), AFP (2022)。素数法の非空有限集合での和集合の下界を利用。形式化の再実行はしていない。
- E. Horowitz, S. Sahni, [Computing Partitions with Applications to the Knapsack Problem](https://doi.org/10.1145/321812.321823), JACM (1974)。書誌と[後続研究の解説](https://ijcai.org/proceedings/2011/106)で半分割法の系譜を確認。本稿の半分割は左をハッシュ度数表、右を逐次走査とする。任意の重みを各1回選べる部分和問題から、同じべき集合から重複を許し選ぶ本問題への帰着を仮定しない。

## 一方向性の比較基準

- O. Goldreich, [Foundations of Cryptography, Vol. 1, Ch. 2](https://doi.org/10.1017/CBO9780511546891.003) (2001), §2.2, Definition 2.2.1。出版社の章概要と定義の本文を参照。標準の一様ビット列の定義と、[本稿で明示した添字・分布付きの評価](distribution.md)を区別する。
- M. O. Rabin, [Digitalized Signatures and Public-key Functions as Intractable as Factorization](https://hdl.handle.net/1721.1/149499), MIT-LCS-TR-212 (1979)。MIT の書誌・要旨を確認。本稿で用いる単元上の平方根と因数分解の関係は、分布と成功確率を限定して本文で直接証明した。
