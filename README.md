# Power-Sum Equations

整数のべき乗を足し引きして、どの整数を表せるか。共通の次数 $m$ と正負の項数 $p,q$ を独立に動かし、解の存在、個数、最小高さ、剰余の分布を調べる。

$$
E(m,p,q,c)\colon\quad \sum_{i=1}^{p}x_i^m-\sum_{j=1}^{q}y_j^m=c
$$

主な対象は非負整数で、空和は0、$0^0=1$ とする。正整数に限定した結果には元の仮定を用いる。コードの `n` は次数 $m$ を表す。[記法と計数規約](foundation/docs/notation.md) · [対象集合の定義](studies/inference/papers/solution-sets.md) · [テーマ別の全研究とデータ](studies/README.md)

[公開論文の一覧・日英の本文・版別 DOI・検算手順](publications/README.md)

- 整数解を調べる　[固定差の四立方と多項式族の障害](publications/README.md#p03) · [符号を固定した四乗和の必要十分条件](publications/README.md#p15)
- 剰余の個数を調べる　[離散凹性の最小反例](publications/README.md#p01) · [アイゼンシュタイン商の公式](publications/README.md#p02) · [共通シフトの丸めによる差](publications/README.md#p17)
- 全剰余を覆う配分を調べる　[全法に共通の最小項数](publications/README.md#p16) · [正9項・負13項で成功し、正負各11項で失敗する例](publications/README.md#p18)

## 符号の配分とべき剰余の個数

法37で12乗すると、得られる剰余は $R=\{0,1,10,26\}$ の4種類になる。零と反復を許して4項を選ぶと、正負の配分だけで到達できる剰余の数が変わる。

| 正の項数 | 0 | 1 | 2 | 3 | 4 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 負の項数 | 4 | 3 | 2 | 1 | 0 |
| 異なる剰余の数 | 28 | 34 | 37 | 34 | 28 |

正負2項ずつなら全剰余を覆い、足すだけなら6項を要する。[初歩からの解説](studies/order-three/papers/beginner-guide.md) · [節約は高々1項という予想への反例](studies/sign-splits/papers/counterexample.md) · [検算コード](studies/sign-splits/papers/reproduce_counterexample.py)

**一般の結果**　整数法 $N\ge2$、次数 $m\ge1$ で、単元を $m$ 乗した像がちょうど3要素とする。非単元も含む全像を $R$、総項数を $k$ とすると、$g_k(p)=|pR-(k-p)R|$ は対称で離散凹、すなわち隣り合う値の差は非増加となる。従って正負を均等に近づけると像数は減らない。表の例では差が $6,3,-3,-6$ になる。

[格子商での閉形式と証明](studies/discrete-concavity/mathematics.md) · [数値例と6,985分割の検算](studies/discrete-concavity/results.md) · [先行研究](studies/discrete-concavity/literature.md) · [仮説と証明の対応](guides/results.md)

**一般の位数では三つの予想が崩れる。** 法2281・120乗・4項で到達数は $2053,2262,2243,2262,2053$。中央に近づくと減ることがあり、中央が最大とも限らない。法7669・36乗では2項の純和が7456種類、差が7243種類で、純和最小も崩れる。これらは各違反の最小法である。

[入門と反例](studies/signed-monotonicity/README.md) · [素数冪への還元・固定次数の有限判定](studies/signed-monotonicity/mathematics.md) · [最小性の検算と被覆予想の反例](studies/signed-monotonicity/results.md)

**最小失敗次数は36。** 35乗までは全整数法・全項数で離散凹性が成立する。36乗では法7669・2項の同じ例で離散凹性、中央への単調性、中央最大、純和最小がすべて崩れる。36乗でも3項以上なら全整数法で四条件が成立する。

[初学者向け解説](studies/first-failing-degree/README.md) · [合成法の有限判定と最小性の証明](studies/first-failing-degree/mathematics.md) · [検算結果](studies/first-failing-degree/results.md)

すべての剰余を覆えても、整数方程式の解の存在は保証されない。

## 各剰余を何通りで作れるか

同じ法37の例で、基数の順序付き4つ組を数えると、1つの剰余に集まる最大解数は全項正で248,880、正負2項ずつで312,769になる。到達できる剰余が増えても、全剰余にわたる解数の二乗和はどちらも280,144,362,241である。

一般に総項数を固定すると二乗和は符号配分によらない。偶数項では正負同数で最大解数と三乗以上の整数乗和が最大になる。ほかの配分がそのうち一つでも同点なら、解数列全体が平行移動で一致する。基数の組とべき剰余の組で同点条件は異なる。

[法3からの入門](studies/residue-counts/README.md) · [素数冪ごとの同点条件](studies/residue-counts/equality.md) · [奇数項の反例](studies/residue-counts/results.md) · [候補数と逆像探索](studies/residue-counts/search.md)

## 素数冪の漸化式における例外

[日本語ノート](studies/catalogue/notes/power-residue-recurrence/note.ja.md)（[PDF](studies/catalogue/notes/power-residue-recurrence/note.ja.pdf)） · [English note](studies/catalogue/notes/power-residue-recurrence/note.en.md)（[PDF](studies/catalogue/notes/power-residue-recurrence/note.en.pdf)） · [原資料との対照](studies/catalogue/notes/power-residue-recurrence/source-comparison.csv)

ノートでは $k$ が次数、$p$ が素数を表す。法 $p^e$ の全 $k$ 乗剰余の種類数を $I_e$、$I_0=1$ とする。Mathar が記した漸化式は $(p,k,e)=(2,2,3)$ で左辺3、右辺4となる。ノートは $k\ge1, e\ge k+1$ でこの例外が唯一であることを証明する。訂正の対象は漸化式の境界条件であり、Seraj の一般計数公式はこの反例と整合する。原著者や掲載誌による正誤表ではない。

## 三次方程式の最小解

$$34^3-14^3-23^3-29^3=4$$

この例は[ChatGPTによる計算機探索](studies/cubic-height/papers/knownness-and-next-work.md)で得られた。数学上の優先権は未確定。非負整数で $E(3,1,3,4)$ の最小高さは34。高さ34以下には負側の置換による6解があり、置換を同一視すると1解になる。高さ5000以下では32代表・順序付き189解。高さを制限しないこの符号配分の総数は未確定。左右交換も含め、指定した572条件の判定は存在252・非存在320となった。

[証明](studies/cubic-height/papers/mathematics.md) · [全有限解](studies/cubic-height/data/solutions.json) · [探索範囲と実測値](studies/cubic-height/data/finite-verification.json) · [境界表の更新](studies/cubic-height/papers/boundary-update.md)

負側を $a\le b\le d$ と並べる。差 $h=x-d>0$ と $a$ を固定した場合、解が無限にあるのは $h^3=4(a^3+c)$ のときに限る。定数4ではこの条件は成立しない。一方、正2項・負2項へ移ると高さ34の解から無限列を構成できる。

[差を固定する考え方](studies/cubic-constructions/README.md) · [整数点・合同条件・変換の証明](studies/cubic-constructions/mathematics.md) · [201定数の最小高さ](studies/cubic-constructions/minima.csv) · [検算と解の分布](studies/cubic-constructions/results.md)

特に $x-d=2$ では $z=d+1$ と置くと $a^3+b^3+2=6z^2$。高さ800万以下で13代表がある。$a,b$ がどれか一つの指定された直線上にある場合は有限個である。[有理係数の一変数多項式で無限族を作ることも不可能](publications/README.md#p03)だが、差2全体の無限性は未確定。

[差2の解の作り方](studies/gap-two/README.md) · [局所条件と個数の上界](studies/gap-two/mathematics.md) · [構成の限界](studies/gap-two/families.md) · [解の一覧と反例](studies/gap-two/results.md)

## 一解を見つける費用と最小高さを求める費用

奇数15を平方の差で表すなら、$8^2-7^2$ でも $4^2-1^2$ でもよい。最小高さを求めると、最も近い因子対が分かる。合同式では、許す根の範囲によって単項の平方でも存在判定の難しさが変わる。

[入門と探索の手順](studies/inverse-complexity/README.md) · [計算量と帰着](studies/inverse-complexity/mathematics.md) · [解数分布と再抽出の成功率](studies/inverse-complexity/distribution.md) · [比較実験](studies/inverse-complexity/results.md)

## 手元で検算する

Linux、Python 3.12、全履歴を含むGit cloneを使う。先頭2本は標準ライブラリだけで単独実行できる。リポジトリ直下から、未使用の出力先を指定する。

```bash
python studies/catalogue/notes/power-residue-recurrence/minimal_counterexample.py
python studies/sign-splits/papers/reproduce_counterexample.py
python pslab.py math count --n 2 --p 2 --q 1 --c 0 --height 5
python pslab.py check r3-006 --out build/concavity
python pslab.py integrity
python pslab.py compare
```

計数例は順序付き13解、同符号の置換を除くと7軌道。 `compare` は保存表をマニフェストと照合し、表数・主行数・命題台帳にある命題数を表示する。[離散凹性の検算](studies/discrete-concavity/results.md)は独立した計算で、閉形式と直接列挙を照合する。

- [再現環境と全件検査](guides/reproduction.md) · [読者向けZIP](guides/research.md#読者向け配布) · [検証の範囲](guides/validation.md)
- `python pslab.py serve` で[分析画面](http://127.0.0.1:8765/analysis/)を起動できる。[観察例](http://127.0.0.1:8765/analysis/tours.html) · [境界の更新](http://127.0.0.1:8765/analysis/r4-001.html) · [格子の表示](http://127.0.0.1:8765/analysis/r3-004.html)
- [文献](foundation/papers/references/references.csv) · [主張と出典](foundation/papers/references/claims.csv) · [検証・訂正の記録](archive/README.md) · [引用情報](CITATION.cff) · [ライセンス](LICENSE.md) · [寄稿方針](CONTRIBUTING.md)

調査、仮説・証明案の作成、実装、検証、文書作成、独立レビューにAIを利用している。AIレビュー、有限計算、形式化した補題はそれぞれ対象が異なる。研究全体の形式証明、人間の専門家による査読、新規性や優先権の確定を意味しない。[研究方針と開示](foundation/docs/research-policy.md)
