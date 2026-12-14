# 先行結果との接点と残る問い

2026年12月15日。下記の公開版の該当箇所と、[基準版](https://github.com/oz-coden/power-sum-equations/tree/9b3ce436d0d92d16e4f91794886cbdd08970a200/studies)を比較した。網羅的調査ではなく、新規性・優先権は未確定である。

## 一般の集合とべき乗像

- G. Iyer, O. Lazarev, S. J. Miller, L. Zhang, [Generalized More Sums Than Differences Sets](https://web.williams.edu/Mathematics/sjmiller/public_html/math/papers/ILMZ_MSTD20.pdf), Theorem 1.1。異なる符号配分の間で指定方向の大小関係を持つ有限整数集合の存在を扱う。十分大きな法へ移せば各和差集合で還元が単射になるが、集合がべき乗像になる保証はない。今回の反例では零を除く集合が素体の乗法部分群である。
- B. Bajnok, R. Matzke, [The Minimum Size of Signed Sumsets](https://arxiv.org/pdf/1412.1608), 第1節。符号を選べる和集合で、零が使える本設定では相殺分を零に回せるため全分割の和集合に対応する。各分割の個数や同一分割による全被覆とは区別する。
- K. Betsumiya, M. Hirasaka, T. Komatsu, A. Munemasa, [Upper bounds on cyclotomic numbers](https://arxiv.org/pdf/1109.6539), Lemmas 2.1–2.2。論文の $x-1$ と本稿の $1-x$ は剰余類の添字の置換で対応する。二乗和と比の全単射は既知であり、[第3節](mathematics.md)では空セルを排除して検査すべき素数を有限化するために使った。

## 被覆と格子

J. A. Cipra, T. Cochrane, C. Pinner, [Heilbronn’s conjecture on Waring’s number (mod p)](https://www.math.ksu.edu/~cochrane/research/heilbronn.pdf), Theorem 2(a) は位数3で純和と符号を選べる場合の被覆数を与える。A. Alnaser, T. Cochrane, [Waring’s number mod m](https://www.math.ksu.edu/~cochrane/research/waringmodm.pdf), 第1節 の素数冪成分の最大公式は純和を対象とする。法471917で破れるのは、ある一つの符号配分を全成分に共通して選ぶときの最大公式である。

基準版では R3-002 が飽和の持続と固定分割の直積、R3-003 が諸予想の含意を整理した。R3-004～006 は Eisenstein 格子の被覆・衝突・離散凹性を扱い、単元像位数3の全整数法で C を証明した。位数9の積での C 違反は M を保っていた。今回は小さい法への還元により位数3の定理を使える範囲を広げ、単一素数でも C と M が分かれる例、M と B が分かれる例を得た。位数5の例に格子の三方向の公式を適用していない。

## 解数の多さと到達数

R3-007 の二乗和不変性は、基数を数える場合にも、異なるべき剰余を等重みで数える場合にも成立する。後者で解数を $D(c)$ とすると Cauchy–Schwarz より

$$
g_k(p)\ge\frac{|R|^{2k}}{\sum_c D(c)^2}.
$$

右辺は共通の下界で、大小の順序までは与えない。法16273・48乗の2項なら、差で零を作る組は340通りあり、和で零を作る組は $(0,0)$ だけである。差が偶数項の最大解数を達成しながら、到達数では和に負ける。法37・12乗の4項では逆に中央で到達数も最大になる。高次モーメントの極値と台の大きさの違いが具体的に分かる。

## 残る問い

1. M、B、P のそれぞれが初めて破れる**次数**はいくつか。今回の範囲では奇数次数はすべて成立し、最小の失敗次数は各々12以上36以下の偶数に絞られる。固定次数の有限判定が使える。
2. 2項の P 違反を起こす素数は無限にあるか。法を同じ素数の冪に上げて得る無限族とは区別する。3項以上での P の一般的な成否も今回の結論には含めない。
3. 中央の欠落が対になるという必要条件に加えて、欠落の発生自体を乗法部分群の算術からどこまで予測できるか。特に位数5での全被覆分割の連結性が崩れる条件を求めたい。

これらは本研究の未判定事項であり、分野全体での未解決性を主張しない。
