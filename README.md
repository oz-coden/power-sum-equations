# Power-Sum Equations · Version 2

一般化べき乗和方程式

$$
E(m,p,q,c)\colon\quad \sum_{i=1}^{p}x_i^m-\sum_{j=1}^{q}y_j^m=c
$$

の整数解について、存在・非存在、個数、分布、合同障害を調べる。次数と変数の個数は独立で、実装の `n` は次数を表す。定義域、順序、置換による商、原始性、高さの扱いは各研究の条件に従う。[記法](foundation/docs/notation.md)と[正式定義](studies/phase-0/papers/formal-definitions.md)を参照。

## 現在の成果

**R3-006 を正式受入。** 任意の整数法 $N\ge2$ と次数 $m\ge1$ で、単元の $m$ 乗像の位数が3なら、非単元も含む全像 $R=\{x^m\bmod N\}$ に対して、固定した総項数 $k$ の像数 $g_k(p)=|pR-(k-p)R|$ は対称かつ離散凹である。零と反復を許し、異なる剰余を一度ずつ数える。正負の項数が均等に近づくほど像数は非減少で、純和が最小、均等分割が最大となる。

V1から移行した12研究には[大域56件・局所31件の命題と説明](archive/math.json)、主データ64組、280,726行がある。R3-006 の4命題と有限検証6,985分割は別集計で、表の「主行」は移行時の主データ行数を示す。R4の証拠ノード、反例、画像プール、同じ表のCSV版も別に管理する。

| 研究 | 読み始める資料 | 主行 |
| --- | --- | ---: |
| Phase 0 | [定義・文献・既知解](studies/phase-0/papers/executive-summary.md) | — |
| Phase 1 | [計数・合同証明書・48小領域](studies/phase-1/papers/executive-summary.md) | — |
| Phase 2 | [推論規則と証明書](studies/phase-2/papers/inference-and-certificates.md) | — |
| Phase 3 | [探索・逆像・手法比較](studies/phase-3/papers/data-dictionary.md) | 16,921 |
| Phase 4 | [剰余像・境界・探索費用](studies/phase-4/papers/experiment-spec.md) | 143,329 |
| Phase 5 | [命題の統合と研究索引](studies/phase-5/papers/executive-summary.md) · [漸化式の訂正ノート](studies/phase-5/papers/notes/power-residue-recurrence/note.ja.md) | — |
| R4-001 | [三次方程式の有限境界と最小性](studies/r4-001/papers/results.md) | — |
| R3-001 | [剰余像と符号分割の広域実験](studies/r3-001/papers/results.md) | 48,040 |
| R3-002 | [加法的飽和](studies/r3-002/papers/results.md) | 35,088 |
| R3-003 | [符号分割の最適性と反例](studies/r3-003/papers/results.md) | 3,677 |
| R3-004 | [位数3の飽和境界](studies/r3-004/papers/results.md) | 23,825 |
| R3-005 | [衝突数と素数冪](studies/r3-005/papers/results.md) · [訂正](studies/r3-005/papers/correction-L01.md) | 9,846 |
| R3-006 | [固定符号和の像数と離散凹性](studies/r3-006/results.md) · [証明](studies/r3-006/mathematics.md) · [先行研究](studies/r3-006/literature.md) | — |

### R3-006 で解決した仮説と適用範囲

[R3-004](studies/r3-004/papers/hypotheses.json)・[R3-005](studies/r3-005/papers/hypotheses.json)の仮説記録は各研究の執筆時点の状態を示す。次の4課題は [R3-006 の通常証明](studies/r3-006/mathematics.md)で解決した。

| 先行仮説 | 結論 |
| --- | --- |
| R3-004-H03、R3-005-H01 | 衝突開始から飽和までを含む全項数で、均等方向の単調性が成立する。 |
| R3-005-H02 | 均等分割は常に最大。R3-005 の循環ノルム商では最大点をすべて分類した。 |
| R3-005-H03 | 混合分割の像数は純和以上。上記の循環ノルム商では純和が全体を覆うときに限り等しい。 |
| R3-005-H05 | 校正後に追加された離散凹性の予想を証明した。 |

**格子商（P01・P02）**　$a\ge b\ge0,\ a>0$ とし、$(a,-b),(b,a+b)$ が生成する格子による $\mathbb Z^2$ の商（位数 $M=a^2+ab+b^2$）を考える。非原始の場合と法3の補正を含め、衝突後の欠損を4項で表す。R3-005-H04 に関する「同一像に重なる点は高々3点」という議論は $k<a+b$ に限り、それ以降は被覆を使う。R3-005 の条件 $a>b>0,\ \gcd(b,M)=1,\ 3\nmid(a-b)$ の下で $T=a+b-1$ とおくと、$3k<2T$ では中央の1点または2点だけが最大。$3k\ge2T$ では $[T-k,2k-T]\cap[0,k]$ の全整数点が最大となる。

**整数法（P03・P04）**　冒頭の位数3の場合に、格子商の厳密増加条件や等号条件を一律には適用しない。単元像位数9の例 $N=727\cdot769=559063,\ m=30976,\ k=17$ では、各素数法で離散凹でも積の $p=1$ で二階差分が $+75$ となる。この例でも均等方向の単調性は保たれる。位数を制限しない一般単調性は本研究では未解決である。

[独立AI数学レビュー](https://github.com/oz-coden/power-sum-equations/pull/16#pullrequestreview-6320575315)の対象と統合時のtreeは[確定研究の索引](archive/index.json)に記録した。V1の各監査は当時の確定treeが対象で、V2の検証範囲は[検証手順と判定](guides/validation.md)に示す。新規性・優先権・人間の専門家による査読は未確定。有限検証は通常証明を補うもので、剰余像の被覆から整数方程式の大域的可解性は結論できない。

## 最初の実行

Linux、Python 3.12、Gitの全履歴を使う。リポジトリ直下の `pslab.py` は絶対パスでも起動できる。出力先は実行したディレクトリが基準で、既存の実行記録は上書きしない。

```bash
python pslab.py list
python pslab.py math count --n 2 --p 2 --q 1 --c 0 --height 5
python pslab.py integrity
python pslab.py compare
python pslab.py check r3-006 --out build/r3-006-check
python pslab.py experiment r3-005 --out build/experiment
python pslab.py serve
```

R3-006 の `check` は閉形式で生成した像数表を集合の直接列挙と照合する。[検証範囲と再現手順](studies/r3-006/results.md)を参照。

例の計数は非負整数で順序付き13解、左右それぞれの置換を除くと7軌道になる。`integrity` は台帳、入力、依存方向、資料参照を調べる。`compare` は保存データ・命題索引と固定した参照値の照合、`check` は各研究の検査、`experiment` は隔離再生成を行う。R3の事前校正が時間枠超過を予測した場合、その実行は未完了で終了する。

分析画面は [主画面](http://127.0.0.1:8765/analysis/)・[観察例](http://127.0.0.1:8765/analysis/tours.html)・[境界履歴](http://127.0.0.1:8765/analysis/r4-001.html)・[位数3の格子](http://127.0.0.1:8765/analysis/r3-004.html) から開く。Ctrl+Cで終了する。

## ガイド

- [構成と依存契約](guides/architecture.md) · [研究の追加、検証、配布](guides/research.md)
- [再現と統合後の転送確認](guides/reproduction.md) · [品質方針](guides/guarantees.md)
- [確定研究と訂正の来歴](archive/index.json) · [保存証拠](archive/evidence) · [来歴付き文献](foundation/papers/references/references.csv)
- [ライセンス](LICENSE.md) · [引用情報](CITATION.cff)

保存論文の相対参照・旧コマンドは執筆時の論理名を含む。資料を横断する際は `python pslab.py stage r3-005 --out build/reading` で論理配置を取り出す。実行には現行のCLIを使う。移行時の台帳と旧実装はGit履歴から参照できる。

## 正式候補と再現の区別

[新規研究の出力契約](guides/research.md)に従い、生成した全成果物を独立計算と照合する。工程ごとに入力を再展開し、集計時にも実ファイルと来歴を検査する。[保証の範囲](guides/guarantees.md)と[静的依存検査の限界](guides/architecture.md)を参照。候補は独立監査待ちの自己検証結果である。
