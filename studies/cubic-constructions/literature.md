# 先行研究と符号条件の照合

2026年12月14日確認。整数に負数を許すと、負号を基数に移せる。非負整数で負号の個数を指定すると、この置き換えの逆向きには符号の検査が要る。例えば $4=1^3+1^3+1^3+1^3=4^3+4^3+1^3-5^3$ で、いずれも正1項・負3項にはならない。

## 四立方和とペル方程式

- L. J. Mordell, [On the Four Integer Cubes Problem](https://doi.org/10.1112/jlms/s1-32.3.383-t), J. London Math. Soc. 32 (1957), 383。出版社掲載の要旨で1936年の定理と訂正条件を確認。対の和の積の負が正の非平方数で、両方の対の差が同時には零でないときに無限性を得る。例えば符号付き基数を $(-5,1),(4,4)$ と組めば32は非平方で第1対の差は非零。これで定数4の符号自由な無限性は既知理論から従う。[MathOverflow の2024年の議論](https://mathoverflow.net/questions/478556/infinite-number-of-decompositions-into-sum-of-four-cubes)にもこの例と変換式がある。議論自体は査読論文として扱わない。
- [連分数とペル方程式](https://crypto.stanford.edu/pbc/notes/contfrac/pell.html)の周期と収束分数の定理を参照。[定理3・4](mathematics.md)は変換を明示し、原始性、各段の符号、定数4で同じ対のまま元の符号へ戻れない範囲を別途証明する。定数4の符号自由な無限性を新規の結果とはしない。
- V. A. Dem’yanenko, [Sums of four cubes](https://www.mathnet.ru/eng/ivm2756), 1966, no. 5, 64–69 は書誌を確認。定理の範囲は A. Sutherland, [On a question of Mordell](https://math.mit.edu/~drew/Mordell2022.pdf), Mordell 2022, “Sums of four or more cubes” で照合した。$c\not\equiv\pm4\pmod9$ での無限性は符号自由の結論。除外類にある個々の数の非存在を主張する定理ではない。

## 構成式、整数点、有限体

- A. Choudhry, [Expressing an Integer as a Sum of Cubes of Polynomials](https://math.colgate.edu/~integers/y26/y26.pdf), Integers 24 (2024), A26, `1, Theorem 1。冒頭の Werebrusow と Mahler の恒等式を使用。前者を $u$ 倍した基数に $-a^3$ を添えると定理1の $n=kt$ が得られる。後者も同様に使える。Theorem 1 の $p^3+q^3$ と $2(p^6-q^6)$ はいずれも法9で $\pm4$ に届かない。歴史的な帰属は同論文の記述による。
- J. H. Silverman, [The Arithmetic of Elliptic Curves](https://www.math.ens.psl.eu/~obenoist/refs/Silverman.pdf), 2nd ed., IX, Corollary 3.2.1。数体を有理数体、許す場所を無限素点だけとして、非特異な曲線の整数点の有限性を利用。特異な場合は分母の整除性から直接列挙する。
- L. Gallardo, [Waring’s Problem for Polynomial Cubes and Squares over a Finite Field with Odd Characteristic](https://www.emis.de/journals/PM/61f1/pm61f103.pdf), Portugaliae Mathematica 61 (2004), Lemma 4.1(a)。使用箇所は標数2,3以外の有限体での二立方和。零を許すので、両方の立方の非零性を要求する別の例外条件を混ぜない。

## 既存の高さ記録

- [高さ34の証人と最小性](https://github.com/oz-coden/power-sum-equations/blob/a8ec229cafeeb1604b93f51612aca7e183aa0d5b/studies/cubic-height/papers/mathematics.md)は同じ基数条件。今回の計算もその箱を含む。今回確認した資料からは、この組の初出を確定していない。
- [既存の境界表](https://github.com/oz-coden/power-sum-equations/blob/a8ec229cafeeb1604b93f51612aca7e183aa0d5b/studies/finite-images/data/boundary-guarantees.json)の末尾000220は、[Booker と Sutherland の三立方和3](https://simonscollab.icerm.brown.edu/2019/09/new-solution-for-the-sum-of-three-cubes-for-3/)から $2^3$ を引いた高さ569936821221962380720の存在証人。今回の $c=-5$ の最小高さ304とは両立する。元の三立方和の最小性については何も含意しない。

この比較は確認した版・箇所での適用範囲に限る。既知例の網羅、文献全体における未解決性や発見の優先権の確定は行っていない。
