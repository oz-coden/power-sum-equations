# R3-005 データ辞書と再現

2主dataset、9,846行。旧62dataset/270,880行を保存し、合計64dataset/280,726主行となる。CSVとJSONLは重複符号化で二重加算しない。以下の局所IDはこのmanifest内で用いる。

| ID | ファイル | 行数 | 意味 |
|---|---|---:|---|
| `families` | families.csv.gz / families.jsonl.gz | 42 | 新規35素数、既観察の37/127、5素数冪の対象・閾値 |
| `collisions` | collisions.csv.gz / collisions.jsonl.gz | 9,804 | 一つの(M,m,p,q)における正確な像・fiber・重複 |

各JSONLはgzip圧縮。manifestのsha256/csv_sha256は**解凍後**のbytes。行IDは`R35F-M-m`、`R35S-M-m-p-q`。源と保証は[contract](contract.json)、[manifest](manifest.json)、[実行receipt](execution.json)を併読する。

## 数学的対象と被覆

新規は1000<P≤1500の全素数P≡1 mod3、代表次数m=(P−1)/3。発見19/確認16family。比較は37/12、127/42、49/14、343/98、169/52、361/114、961/310の7条件。前5条件は旧観察、最後2条件は新しい素数冪比較であり、盲検prime確認区画とはしない。

各familyで最初の衝突ceil((2a+b)/3)≤k<Tの全k・全p≤floor(k/2)、境界0/衝突直前/E/Tを保存。重複境界は除く。反対側の符号分割はS(q,p)=−S(p,q)、fiberもr↦−rで正確に復元できる。省いた衝突前と全分割飽和後は既証明範囲で、無目的な再列挙を避けた。固定kは687条件、保存半分割9,804、全符号分割へ復元すると19,240条件。個々のCSV行はその範囲の厳密な剰余像で、無限域の整数解の個数ではない。

fiberは**整数係数点Dから剰余への写像πの原像数**。元の基数タプルの原像数・順序付き整数解の個数とは異なる。一般Subjectのordered/side/storageや高さを勝手に再定義したものではなく、専用の有限剰余対象を扱う。一般checker次数上限64は不変。

## 列と型

| dataset | 列 | 型・定義 |
|---|---|---|
| 両方 | `record_id`,`implementation_sha`,`input_hash`,`block` | 文字列。生成source・入力束縛・解釈区画 |
| 両方 | `M`,`m`,`complete` | 厳密整数、厳密整数、真偽値。completeは計画範囲だけの完了 |
| families | `a`,`b`,`z`,`R` | ノルム表示、根、正確な4要素配列 |
| families | `T`,`E`,`U`,`norm_T` | 実測三閾値とa+b−1。理論を期待値だけで置換していない |
| families | `first_collision`,`ks`,`signed_rows` | 最初の衝突k、保存対象kの完全リスト、行数 |
| families | `prime_class` | Mの素数性。比較37/127もtrueであり、新規35条件の区画フラグではない |
| collisions | `family_id`,`p`,`q`,`k` | 親参照、正負項数、k=p+q |
| collisions | `points`,`image_count`,`excess` | V、I、V−I |
| collisions | `pair_count`,`triple_count` | 同じ剰余の点ペア総数C₂、3点組総数F |
| collisions | `histogram` | [n₀,n₁,n₂,n₃]。未到達を含む全M剰余の分布 |
| collisions | `fibers_0123` | **文字列**。文字位置rの値が剰余rのfiber多重度。長さM、数値へ変換しない |
| collisions | `residues_hex` | **文字列**。bit rが1なら剰余rが到達可能 |
| collisions | `edge_overlaps`,`triangle_overlaps` | 最近接3方向の交差数、基本三角形2方向の交差数 |
| collisions | `full` | I=Mという真偽値 |

CSVの配列・真偽値はJSONセル。文字列列の自動数値推定を避ける。欠損を0へ変換しない。主行以外に、5完全素数冪frontier、図の91点CSV、2観察設定、区画要約、SMT試行記録等を補助資料として保存する。

## 再現と検査

```bash
python verification/r3_005_checker.py --data datasets/r3-005
python -m verification.r3_005_research
python research/r3-005/reproduce.py
```

正式生成は保存source`01f2fd0499f8019965b5ae1948378abe61e5d1eb`で`python experiments/r3_005.py --output <存在しない出力先>`。校正・生成・独立検算を親60秒deadline、worker仮想メモリ512MiBで実行し、成功後のみatomic publishする。既存出力は上書きしない。保存上限50MB、主50,000行を維持する。実測の34.95秒を別環境の保証とはしない。

Python標準ライブラリで`gzip.open(...,'rt')`と`json.loads`により読める。集合復元は`bits=int(row['residues_hex'],16)`、`{r for r in range(row['M']) if bits>>r&1}`。同じ画像数でも正確集合やfiberが違う可能性を検査し、件数だけで同一としない。

[研究者向け図と教材](../../research/r3-005/beginner-guide.md)へ。独自資料の権利範囲にCC BY4.0、コードにMITを適用する既存方針を維持する。
