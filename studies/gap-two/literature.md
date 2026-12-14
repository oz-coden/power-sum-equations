# 先行研究との対応

2026年12月15日（日本時間）確認。固定差2で $0\le a\le b<z$ を課した整数点を対象とする。以下は適用箇所と留保である。

## 直接利用した結果

- [立方差を固定したときの整数解](https://github.com/oz-coden/power-sum-equations/blob/be556b51e748a2412bd5e2775089cea11140c051/studies/cubic-constructions/mathematics.md)、定理1・2・4。固定した $h,a$ での有限性、$h$ だけを指定した法63の判定、同じ対を保つ整数ペル変換の符号制限を出発点にした。[同じ版の計算](https://github.com/oz-coden/power-sum-equations/blob/be556b51e748a2412bd5e2775089cea11140c051/studies/cubic-constructions/results.md)に $(245,473,4482)$ と差2の最小高さがある。ここでは基数と半和を別々に指定し、さらに直線と低次の多項式を調べた。
- J. H. Silverman, [The Arithmetic of Elliptic Curves](https://www.pdmi.ras.ru/~lowdimma/BSD/Silverman-Arithmetic_of_EC.pdf), 2nd ed., VIII, Corollary 7.2(a) と IX, Corollary 3.2.1。整係数短形式における有理ねじれ点の整性と、固定した楕円曲線上の $S$ 整数点の有限性を使用した。有限個の分母素数を許す場合も後者が使える。
- A. V. Sutherland, [18.783, Lecture 8, Theorem 8.1](https://math.mit.edu/classes/18.783/2015/LectureNotes8.pdf), Spring 2015。有限体上の楕円曲線の点数評価。特異な還元は直接解を与えて別に処理した。
- E. González-Jiménez, [Three cubes in arithmetic progression over quadratic fields](https://arxiv.org/pdf/0909.0227), Corollary 3。中央が非零である有理数の三立方等差数列は定数列に限る。定理5で重根を排除する部分に使った。二次体上での存在判定は使わない。
- [Sum of Two Squares](https://crypto.stanford.edu/pbc/notes/numberfield/sumsquares.html) の $1\bmod4$ の素数の表現と、二平方和の積の恒等式から定理2の条件3の表現が得られる。逆は $3\bmod4$ の素数が二平方和を割れば両方を割ることによる。[MIT 18.785, Lecture 18, 第18.4節](https://math.mit.edu/classes/18.785/2021fa/LectureNotes18.pdf) の既約剰余類の素数の逆数和を、半和の密度について使用した。

## 関連する族と適用範囲

- A. Choudhry, [Expressing an Integer as a Sum of Cubes of Polynomials](https://math.colgate.edu/~integers/y26/y26.pdf), Integers 24 (2024), A26, 冒頭の恒等式と Theorem 1。四立方和の構成で対象となる $p^3+q^3$ と $2(p^6-q^6)$ は法9で $0,\pm1,\pm2$ に限られ、定数4を含まない。本研究の次数制限では四つの基数のうち二つの差と符号も固定する。
- S. Chan, [Integral points on cubic twists of Mordell curves](https://arxiv.org/abs/2203.11366), 要旨・導入。固定した非平方の $k$ に対する $Y^2=X^3+kB^2$ の族で、整数点を持つ曲線の個数を評価する。ここでの係数 $216(a^3+2)$ では平方因子を除いた部分を一定にしておらず、さらに元の整除性と大小制約がある。族全体への個数評価をこの部分問題に流用していない。
- T. Browning, F. Wilsch, [Integral points on cubic surfaces: heuristics and numerics](https://doi.org/10.1007/s00029-025-01074-1), Selecta Math. 31 (2025), 81, 導入と第6節。アフィン三次曲面の高さ分布を考える上での比較対象。ここでは無限遠の最高次式 $a^3+b^3$ が分解し、三立方和とは異なる。特定の曲面での予測を本式の漸近式とみなさない。
- S. Coccia, [The Hilbert Property for integral points of affine smooth cubic surfaces](https://doi.org/10.1016/j.jnt.2018.11.024), J. Number Theory (2019), 出版社要旨。適切に選んだ数体と場所の集合についての結果や Fermat 三次曲面の事例は、ここで指定した有理整数・符号・大小を保つ無限性を与えない。

式の表記違い、数値例、四立方和、整数点、Mordell 曲線族を照合した範囲で、この特定の制約下の有限・無限を直接決める文献は特定できなかった。文献全体での未解決性、新規性、優先権はいずれも確定していない。
