# Power-Sum Equations · Version 2

一般化べき乗和方程式

$$
E(m,p,q,c)\colon\quad \sum_{i=1}^{p}x_i^m-\sum_{j=1}^{q}y_j^m=c
$$

の整数解について、存在・非存在、個数、分布、合同障害を調べる。次数と変数の個数は独立で、実装の `n` は次数を表す。定義域、順序、置換による商、原始性、高さの扱いは各研究の条件に従う。[記法](foundation/docs/notation.md)と[正式定義](studies/phase-0/papers/formal-definitions.md)を参照。

## 現在の成果

[大域56件と局所31件](archive/math.json)の命題・説明、主データ64組、280,726行を収録。R4の証拠ノード、反例、画像プール、同じ表のCSV版は別に管理する。一般単調性と離散凹性は未解決。数学的新規性と優先権は未確定で、人間専門家の査読は受けていない。V1の独立監査は[各確定tree](archive/index.json)が対象で、V2の評価は[自己検証報告](guides/validation.md)に分けた。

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

## 最初の実行

Linux、Python 3.12、Gitの全履歴を使う。リポジトリ直下の `pslab.py` は絶対パスでも起動できる。出力先は実行したディレクトリが基準で、既存の実行記録は上書きしない。

```bash
python pslab.py list
python pslab.py math count --n 2 --p 2 --q 1 --c 0 --height 5
python pslab.py integrity
python pslab.py compare
python pslab.py check r3-005 --out build/check
python pslab.py experiment r3-005 --out build/experiment
python pslab.py serve
```

例の計数は非負整数で順序付き13解、左右それぞれの置換を除くと7軌道になる。`integrity` は台帳、入力、依存方向、資料参照を調べる。`compare` はV1との内容比較、`check` は保存結果の検証、`experiment` は隔離再生成を行う。R3の事前校正が時間枠超過を予測した場合、その実行は未完了で終了する。

分析画面は [主画面](http://127.0.0.1:8765/analysis/)・[観察例](http://127.0.0.1:8765/analysis/tours.html)・[境界履歴](http://127.0.0.1:8765/analysis/r4-001.html)・[位数3の格子](http://127.0.0.1:8765/analysis/r3-004.html) から開く。Ctrl+Cで終了する。

## ガイド

- [構成と依存契約](guides/architecture.md) · [研究の追加、検証、配布](guides/research.md)
- [全回帰、旧版再現、バックアップ](guides/reproduction.md) · [旧CIの保証との対応](guides/guarantees.md)
- [全資産の移行台帳](archive/migration.jsonl) · [保存証拠](archive/evidence) · [来歴付き文献](foundation/papers/references/references.csv)
- [ライセンス](LICENSE.md) · [引用情報](CITATION.cff)

保存論文の相対参照・旧コマンドは執筆時の論理名を含む。資料を横断する際は `python pslab.py stage r3-005 --out build/reading` で論理配置を取り出す。V1当時の入口と実行手順は `python pslab.py snapshot --out build/v1` で取得できる。


## 正式候補と再現の区別

[新規研究の出力契約](guides/research.md)に従い、生成した全成果物を独立計算と照合する。工程ごとに入力を再展開し、集計時にも実ファイルと来歴を検査する。[保証の範囲](guides/guarantees.md)と[静的依存検査の限界](guides/architecture.md)を参照。候補は独立監査待ちの自己検証結果である。
