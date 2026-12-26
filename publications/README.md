# 公開論文と再現用データ

各行の ID は公開論文とその付属資料を指す。[研究テーマの ID](../studies/README.md) とは別に、論文の版に対応する検算を実行できる。いずれも Zenodo 公開のプレプリント v1.0。P01 は 2026-12-25、P02・P03・P15・P16・P17 は 2026-12-26、P18 は 2026-12-27 公開。引用には各版の DOI を使う。

| 検算 | 論文と本文 | 版別 DOI |
| --- | --- | --- |
| [P01](#p01) | [符号付きべき乗和集合の離散凹性](https://oz-coden.com/research/papers/signed-power-residues/ja/) · [English](https://oz-coden.com/research/papers/signed-power-residues/en/) | [10.5281/zenodo.25632187](https://doi.org/10.5281/zenodo.25632187) |
| [P02](#p02) | [有限アイゼンシュタイン商における固定符号和集合の正確な濃度と離散凹性](https://oz-coden.com/research/papers/eisenstein-sumsets/ja/) · [English](https://oz-coden.com/research/papers/eisenstein-sumsets/en/) | [10.5281/zenodo.25646606](https://doi.org/10.5281/zenodo.25646606) |
| [P03](#p03) | [符号付き四立方方程式の固定差と局所可解性および多項式族の障害](https://oz-coden.com/research/papers/fixed-gaps-four-cubes/ja/) · [English](https://oz-coden.com/research/papers/fixed-gaps-four-cubes/en/) | [10.5281/zenodo.25647958](https://doi.org/10.5281/zenodo.25647958) |
| [P15](#p15) | [符号配分を固定した四乗和の表現可能な整数と原始表現](https://oz-coden.com/research/papers/fixed-sign-fourth-powers/ja/) · [English](https://oz-coden.com/research/papers/fixed-sign-fourth-powers/en/) | [10.5281/zenodo.25652370](https://doi.org/10.5281/zenodo.25652370) |
| [P16](#p16) | [符号配分を固定した局所 Waring 数の大きな値、集積点と被覆可能な配分](https://oz-coden.com/research/papers/local-waring-fixed-signs/ja/) · [English](https://oz-coden.com/research/papers/local-waring-fixed-signs/en/) | [10.5281/zenodo.25652533](https://doi.org/10.5281/zenodo.25652533) |
| [P17](#p17) | [べき乗剰余の符号付き和集合における共通シフトと丸めの差](https://oz-coden.com/research/papers/common-shifts-rounding-gaps/ja/) · [English](https://oz-coden.com/research/papers/common-shifts-rounding-gaps/en/) | [10.5281/zenodo.25658831](https://doi.org/10.5281/zenodo.25658831) |
| [P18](#p18) | [局所 Waring 問題で成功する符号配分の分裂](https://oz-coden.com/research/papers/disconnected-sign-splits/ja/) · [English](https://oz-coden.com/research/papers/disconnected-sign-splits/en/) · [Zenodo](https://zenodo.org/records/25661013) · [English PDF](https://zenodo.org/records/25661013/files/P18-en-v1.0.pdf?download=1) · [日本語原稿を含む補足資料](https://zenodo.org/records/25661013/files/P18-supplement-v1.0.zip?download=1) | [10.5281/zenodo.25661013](https://doi.org/10.5281/zenodo.25661013) |

## 整数解の存在と構成

### P03

$x^3-d^3-a^3-b^3=c$ で差 $h=x-d$ を固定すると、すべての法で可解かどうかは法63で決まる。一方、$c\equiv\pm4\pmod9$ では、固定差を保つ有理係数の一変数非定数多項式解は、有理数を代入しても整数解を一つも与えない。複素数を代入しても像に含まれる整数の組は有限個である（第2節）。

従って $c=4,\ h=2$ で多項式による無限族は何次でも作れない。整数解そのものが有限かは未解決。$h>0,\ h^3\ne4c$ での高さ $H$ 以下の解数上界は $O_{h,c,\varepsilon}(H^{2/3+\varepsilon})$。

[最小高さ](../studies/cubic-height/papers/README.md) · [差の固定](../studies/cubic-constructions/README.md) · [差2の整数点](../studies/gap-two/README.md)

[検算](P03/verify.py)と[C++ の別列挙](P03/crosscheck.cpp)は、差2・定数4で負側を $a\le b\le d$ とする。[半和6万以下の15代表](../studies/gap-two/points.csv)は[引用元の版](https://github.com/oz-coden/power-sum-equations/blob/146c51ba6dbad6440ad15387e45ea64c9c51cb7d/studies/gap-two/points.csv)と同じ表を使用する。高さ800万以下にはちょうど13代表がある。[補足検査](P03/extra_checks.py)は低次の除外と小さい高さの集計を行う。

### P15

正号 $a\ge1$ 個、負号 $b\ge1$ 個、$a+b\ge12$ とする。符号を固定した四乗和で整数を表せる必要十分条件は、法16で区間 $[-b,a]$ に代表元を持つこと。許容される整数には相異なる正の底による原始表現が無限にあり、全整数を覆う最小項数は15である。

[検算](P15/verify.py)は四乗の局所計算に加え、付録の**三乗**の表を扱う。底を非負整数とし、$x^3+y^3+(2p-5)z^3-w^3=n$ の $p=2,3$、$-10000\le n\le10000$ に対する[最小高さ40,002件](P15/range.csv)を[再計算](P15/minima.cpp)する。最大の最小高さは順に538、1384。[原始解の初期値20,001件](P15/primitive.csv)は $p=2$ 用。

## べき剰余と符号配分

以下で $R$ は零を含むべき乗像、$pR$ は重複を許す $p$ 項和集合とする。数える対象は異なる剰余である。

### P01

総項数 $k$ を固定すると、$1\le m\le35$ では全法で $|pR-(k-p)R|$ が $p$ について離散凹になる。最初の失敗次数は36で、法7669では和が7456種類、差が7243種類。第5節は法 $7669^e$ のずれを漸化式で求める。次数を自由にしたときの最小失敗法は2281で、120乗・4項が反例となる。

[符号の単調性](../studies/signed-monotonicity/README.md) · [最小失敗次数](../studies/first-failing-degree/README.md) · [検算](P01/verify.py) · [候補数と反例](P01/expected.txt)

関連する[二項の逆転幅](../studies/first-failing-degree/notes/two-term-gap/README.md)は探索ノート。素数法で非零像の位数を $d$ とするとき $|R+R|-|R-R|\le2d$ という予想は、[追試](../studies/first-failing-degree/notes/two-term-gap/margins.md)を含めても一般には未証明である。

### P02

有限アイゼンシュタイン商で零と1の三乗根の像からなる集合について、固定符号和の濃度を求め、離散凹性、最大点、被覆の閾値を決定する。整数法では単元のべき乗像の位数が3なら、非単元も含む全像で離散凹性が成り立つ。位数9の直積では二階差分が $+75$ となる反例がある。

[位数3](../studies/order-three/papers/README.md) · [衝突数](../studies/collisions/papers/README.md) · [離散凹性](../studies/discrete-concavity/README.md) · [189商・45,882例の検算](P02/verify.py)

### P16

正負両方を使う一つの配分で、すべての法のすべての剰余を覆える最小項数を $K(m)$ とする。論文では $K(m)\ge3m/4$ となる場合の値と、比 $K(m)/m$ の部分列極限を決定する。この局所条件だけで整数解の存在は結論できない。

[次数1から1000までの表](P16/K.csv)には最小項数、成功する正号数の両端、下界の根拠となる法を記録した。[検算](P16/verify.py)は両端の間の全配分も調べる。最小項数で成功する正の項数はこの範囲では常に一区間をなすが、[P18](#p18) ではより高い次数で区間が分かれる。次数3から1000のうち、混合配分の一部が失敗するのは45個。うち正負同数に限るのは94、236、374、514、662、934の6個である。

### P17

素数 $p\equiv1\pmod r$ で非零像の位数 $r\ge5$ が素数のとき、係数への共通シフトを**項数の判定だけ**実数に緩める。固定した正負の項数 $i,j\ge1$ で、十分大きいすべての該当素数に対して到達数が増える必要十分条件は $(i+1)(j+1)\ge r$。

位数5、正1項・負2項では通常10個増える。増加が0個なのは法11、31、41、61、5個なのは法71、101、131で、例外はこれで尽きる。[検算](P17/verify.py) · [別実装](P17/independent_audit.py) · [例外と有限比較](P17/expected.txt)

### P18

**13238乗では、正9項・負13項なら全法で全剰余を表せるが、正負各11項では法66191で10個の剰余を表せない。** 零と反復を許し、正負の項数をともに1以上とする。符号配分は法や目標の剰余に応じて変更しない。

次の6次数では、どの配分についても全法で成功する必要十分条件は、素数 $5m+1$ を法として全剰余を覆うことである。$K$ は成功する最小の総項数、区間は両端を含む整数区間を表す。

| 次数 $m$ | 判定に使う素数 | $K$ | $K$ 項で成功する正の項数 |
| ---: | ---: | ---: | --- |
| 13238 | 66191 | 22 | 7–9、13–15 |
| 21878 | 109391 | 25 | 8–10、12–13、15–17 |
| 35138 | 175691 | 26 | 11–15 |
| 47018 | 235091 | 30 | 10–13、15、17–20 |
| 189282 | 946411 | 38 | 16、18、20、22 |
| 1281594 | 6407971 | 62 | 25、27、29、31、33、35、37 |

この6次数で $K$ を超えて区間が分かれるのは、35138乗の27項と1281594乗の74項だけである。後者では63項でいったん24–39がすべて成功し、74項で14–17、20–54、57–60の三区間に分かれる。13238が均等配分の失敗する最小次数かは、この結果からは決まらない。

[検算結果](P18/expected.txt)の各 `pairs` 行はその次数の極小配分を示す。配分 $(i,j)$ が成功する必要十分条件は、その行に $a\le i$ かつ $b\le j$ を満たす組 $(a,b)$ があること。この判定で任意の総項数を調べられる。

1281594乗について、**法6407971に限って** [P17](#p17) の共通シフトによる緩和を試す。62項では24–38のすべてが成功する。74項では14–60のうち19と55に隙間が残る。[整数条件と緩和後の欠落剰余](P18/shifts.txt) · [目標ごとに配分を変える場合の比較](P18/flexible.txt)

## 再現方法

Linux、Python 3.12、C++17（`c++`）を使用する。リポジトリ直下で実行する。通常検査の Python 部分は標準ライブラリだけを使う。P18 では符号なし128ビット整数を扱える `g++`、`sh`、`diff`、`awk`、`sed`、`grep` も使う。

~~~sh
python publications/check.py P01 P03
python publications/check.py
python publications/check.py P18
python -m pip install numpy==2.3.5 sympy==1.14.0
python publications/check.py --audit
~~~

1. ID を省略すると全論文を順に実行する。指定した論文の入力だけを [SHA256SUMS](SHA256SUMS) と照合し、論文ごとに一時ディレクトリへコピーする。全件実行では一覧の過不足も検査する。P03 の表は登録名 `kits/r4-004/points.csv` から解決し、[表のハッシュ](P03/points.csv.sha256)を照合して `points.csv` として配置する。`publications` 内の `sha256sum -c SHA256SUMS` はハッシュ記録を含むローカルファイルを検査する。共有表本体の照合には `python check.py P03` を使う。
2. 各 `verify.py` の標準出力を `expected.txt` とバイト単位で比較する。P03 は補足検査と別列挙による CSV の照合、P17 は別実装の出力照合も行う。検査の失敗や不一致があれば異常終了する。
3. P18 は[主検算](P18/run.sh)で全法への帰着に必要な有限計算と6次数の配分、シフトの緩和、可変符号の計算を照合する。[別の列挙](P18/orbit.sh)は対象の6素数だけを検査する。さらに[候補素数8リストの照合](P18/candidate_counts.py)と[区間数の恒等式の有限検査](P18/small.py)を行う。
4. `--audit` はさらに [P15 の別実装](P15/other15.py)と、P16 の[数値検査](P16/cases.py)・[別列挙](P16/other16.cpp)の出力を各版の保存記録と比較する。これらの追加検査には NumPy が必要。P18 は SymPy を使う[別実装](P18/audit.py)を実行し、[主検算と比較](P18/compare.py)する。CI では全論文にこの指定を使う。

公開版の付属資料から検算コード、入力表、期待出力を変更せずに収録した。論文の本文・原稿・図版は各版の公開先を参照。P01・P02 のコードは [MIT](../LICENSES/MIT.txt)、原データの著作物部分は [CC BY 4.0](../LICENSES/CC-BY-4.0.md)。P03・P15・P16・P17・P18 の付属資料は公開版の [MIT](LICENSES/MIT.txt) と [CC BY 4.0](LICENSES/CC-BY-4.0.md) の表示を参照。リポジトリで追加したコード・説明には[プロジェクトの区分](../LICENSE.md)を適用する。

研究・検算・執筆および再現手順の整備に ChatGPT を利用した。公開時点で人間による査読は未実施。検算の成功が示すのは指定範囲の有限計算の再現であり、論文の一般定理には本文の証明が必要である。
