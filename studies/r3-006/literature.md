# R3-006　先行研究と論文化の論点

2026年12月13日。固定した集合と総項数に対して符号配分を動かすとき、どの量まで先行結果から読み取れるかを比較した。下記はリンク先の定義・命題を照合した範囲であり、網羅的レビューではない。

## 符号の固定と集合の選択

- G. Iyer, O. Lazarev, S. J. Miller, L. Zhang, [Generalized More Sums Than Differences Sets](https://web.williams.edu/Mathematics/sjmiller/public_html/math/papers/ILMZ_MSTD20.pdf), Theorem 1.1、導入の問 (1)。同じ総項数の異なる符号分割を比べる最も直接的な接点。例えば $(3,1)$ と $(2,2)$ で前者の像数が大きい整数集合が存在する。有限の例は十分大きな法に移しても各和差集合内で還元が単射となり、不等式を保つ。したがって有限巡回群という仮定だけでは均等最大性は出ない。本稿では生成元の三項関係と核の回転対称性を使う。
- B. Bajnok, R. Matzke, [The Minimum Size of Signed Sumsets](https://arxiv.org/pdf/1412.1608), §1。係数の絶対値和を指定し、集合のサイズを固定して集合自体を動かす極値問題。$0\in R$ なら彼らの符号付き和集合は $\bigcup_{p=0}^k(pR-(k-p)R)$ と一致する。実際、同一元の正負を相殺して余った枠を零の係数に回せばよい。和集合の個数から各分割の個数やその差分は決まらない。

## 有限環の Waring 問題

- J. A. Cipra, T. Cochrane, C. Pinner, [Heilbronn’s conjecture on Waring’s number (mod p)](https://www.math.ksu.edu/~cochrane/research/heilbronn.pdf), Theorem 2(a), §4。素数法で非零像の位数が3の場合、純和数 $a+b-1$ と目標ごとに符号を選べる数 $\lfloor(2a+b)/3\rfloor$、ノルム格子の幾何が基礎となる。純和の飽和は本稿の $p=k$ の端点。目標ごとに符号を選べる条件は全分割の和集合が全体を覆う条件である。
- A. Alnaser, T. Cochrane, [Waring’s number mod m](https://www.math.ksu.edu/~cochrane/research/waringmodm.pdf), §1 冒頭。純和の閾値は素数冪成分の最大値。固定分割の集合では各成分の直積となる。最大値と個数の積を区別すると、成分ごとの凹性が積へ移らない P04 の位置付けが明確になる。ここでは同論文の他の評価式に依存しない。
- R. A. Podestá, D. E. Videla, [Waring numbers over finite commutative local rings](https://arxiv.org/pdf/2212.12396), Theorem 4.3。局所環上の純和数と Cayley グラフの直径・有向閉路を関係付ける。剰余体の標数と次数が互いに素という仮定がある。分解素数の高冪で単元像が位数3の場合は次数がその素数で割れる。法 $3^e$ でも $e\ge3$ では同様であり、同定理を P03 に一律適用できない。

## Eisenstein 格子と有向グラフ

- A. Thomson, S. Zhou, [Frobenius circulant graphs of valency six, Eisenstein–Jacobi networks, and hexagonal meshes](https://arxiv.org/pdf/1205.5877), §3C, Theorem 6。$c\ge d\ge0$ の Eisenstein–Jacobi グラフの無向距離分布と直径を記述する。同定理が引用する M. Flahive, B. Bose [Theorem 27](https://doi.org/10.1109/TPDS.2009.132) はここでは二次参照であり原証明の確認を主張しない。
- R. Dougherty, V. Faber, [The degree-diameter problem for several varieties of Cayley graphs, I: the Abelian case](https://arxiv.org/pdf/math/9412223), Proposition 2。有向・無向の直径制約を整数格子被覆に直す一般的な枠組み。固定された核格子で、被覆に至る前の像数も各符号配分で求めるのが本稿の問いである。

具体的には $\rho^2-\rho+1=0$ とし $(u,v)$ を $u-v\rho$ に送る。$b_1,b_2$ は $a+b\rho$ とその $-\rho$ 倍で、商は $\mathbb Z[\rho]/(a+b\rho)$。生成元は $1,-\rho,\rho^2$ で和が0となる。この三方向だけの有向球が純和、逆向きも自由に使う無向球が全分割の和集合、本稿の $pR-qR$ は順方向を高々 $p$ 回、逆方向を高々 $q$ 回使える到達集合である。例えば法37では無向直径は3だが、$k=3$ の単一分割の最大像数は25である。無向の球殻公式を足しただけではこの25は得られない。

## 論文化の構成案と限界

1. **主定理**を有限 Eisenstein 格子商の二変数の正確な像数 (1) とする。整数領域、三重衝突の上限、上限違反の相殺、欠損式の順に一つの証明へまとめる。周辺の格子被覆や素数法の既知閾値は出典とともに導入する。
2. **系**として累積係数 (7)、厳密増加と最大点の分類を導き、実際のべき乗像の単元像位数3への還元を独立節に置く。法 $3^e$ の局所像と $\eta=1$ の格子商を混同しない。
3. **限界例**に位数9の積を置く。離散凹性と単調性の論理関係を明確にでき、計算探索の規模に依存しない短い例である。

固定配分の和差集合、signed sumset、local Waring、Eisenstein–Jacobi 距離分布、directed Cayley digraph、lattice covering の語彙で調べた。上記で照合した命題には、式 (1) または (7) をそのまま与える記述を確認できなかった。別の記法での同値性、特に二方向の歩数制約付きの成長関数や格子点列挙の文献は引き続き精査が必要である。論文化の判断には、相殺の証明と適用範囲の第三者による検討、対応する既報の範囲確認が必要となる。新規性、優先権、分野全体での未解決性は未確定である。
