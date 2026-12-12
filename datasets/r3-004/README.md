# R3-004 データ辞書・再現

2主dataset・23,825行。CSVとJSONLは同じ数学データの二つの符号化であり、二重に件数へ数えない。旧60dataset/247,055行に加え、総計62dataset/270,880主行となる。図・2観察設定・3区画要約・既存17family再集計は派生補助資料であり、主行へ追加しない。

| dataset ID | ファイル | 行数 | 正確な意味 |
|---|---|---:|---|
| `families` | `families.csv.gz`, `families.jsonl.gz` | 87 | 各正確像・三閾値・完全frontier |
| `signed` | `signed.csv.gz`, `signed.jsonl.gz` | 23,738 | 固定p,qの全到達剰余集合 |

IDはこのmanifest内での局所ID。行IDは`R34F-M-m`と`R34S-M-m-p-q`。結合は`family_id`で行い、次数と法を省略しない。[manifest](manifest.json)は正確なfield一覧・解凍後の二形式hash・source/input hash・被覆を定義する。[実行記録](execution.json)は測定値・資源制限・停止理由を保存。

## 対象と完全性

素数7≤P≤1000, P≡1 mod3の全80family。次数は代表(P−1)/3。Pの増加順、発見45/確認35に分割。追加7比較familyは[計画](../../research/r3-004/plan.json)どおり。正次数・非負整数基数の剰余像、係数±1、零追加・重複を許す。`domain=residue_ring`, `quotient=ordered`は、剰余の変数枠を順序付きで選ぶ入力の契約。保存値はその像の集合であり、順序付き原像タプル数ではない。変数の置換によって像は変わらないが、原像数との同一視はしない。

全familyで0≤k≤U、p+q=kの全分割を保存。完全frontierはp=0,…,T。p≥Tではq=0で飽和する。k>Uは零追加による持続で説明する。法外・異なる正確像・素数冪一般への被覆は主張しない。

## 列と型

| dataset | 列 | 型・意味 |
|---|---|---|
| 両方 | `record_id`, `implementation_sha`, `input_hash`, `block` | 文字列。sourceは生成commit1f69708、blockは発見/確認/比較 |
| 両方 | `modulus`, `m` | 厳密非負整数（本実験では正）。一般探索次数上限とは別契約 |
| 両方 | `complete` | 真偽値。本行の事前定義有限被覆が完了。大域整数可解性ではない |
| families | `prime_class` | 本研究の素数位数3クラスか |
| families | `a`,`b`,`z` | 素数クラスの表示と根。比較familyではnull |
| families | `unit_order` | 非零単元m乗像の要素数 |
| families | `image`,`nonzero_nonunits` | 正確な整数配列。後者は零を除く非単元像 |
| families | `tau_plus`,`tau_exists`,`tau_all` | 全分割計算から得たT,E,U |
| families | `frontier` | 添字pにおける厳密最小q、p=0,…,T |
| families | `easy_measured` | 目標ごとに符号を変えられるeasy閾値 |
| families | `known_pure`,`known_easy` | 素数クラスの既知理論値。比較ではnull |
| families | `geometry_frontier`,`geometry_points_examined` | 独立格子列挙の最小q・点検査数。比較ではnull |
| families | `candidate_E`,`candidate_frontier` | 生成前に固定した予測。比較ではnull |
| families | `candidate_E_holds`,`candidate_frontier_holds` | 素数クラスでの理論値比較。比較ではnull |
| families | `optimal_splits` | 全目標を覆う最小総項数の全[p,q] |
| families | `failures` | balanced/nondecrease/monotonicの不成立k配列 |
| families | `domain`,`quotient` | 対象型を明示する文字列 |
| signed | `family_id`, `p`,`q`,`k` | 正確な親参照と項数、k=p+q |
| signed | `residues_hex` | **文字列**。bit rが1なら剰余rが到達可能。0≤r<M |
| signed | `residue_count`,`pure_count`,`delta` | 正確な種類数、kRの種類数、前者−後者 |
| signed | `full` | 種類数がMに等しいこと |
| signed | `guarantee_kind` | 有限剰余集合の厳密計算という保証種別 |

CSVの配列・null・真偽値はJSON文字列でセル内に保存する。空欄/未対応を0へ置換しない。bit集合は大きいのでJavaScript Numberや浮動小数へ変換しない。本実験のそれ以外の数値は小さいが、厳密整数という契約を守る。

## すぐ使う

Python標準ライブラリだけで正確集合を復元できる。

```python
import gzip,json
with gzip.open('datasets/r3-004/signed.jsonl.gz','rt') as f:
    rows=[json.loads(line) for line in f]
r=next(r for r in rows if r['family_id']=='R34F-37-12' and r['p']==r['q']==2)
bits=int(r['residues_hex'],16)
exact=[a for a in range(r['modulus']) if (bits>>a)&1]
assert exact==list(range(37))
```

全データの検査と短い独立例：

```bash
python verification/r3_004_checker.py --data datasets/r3-004
python -m verification.r3_004_research
python research/r3-004/reproduce.py
```

正式再生成は`python experiments/r3_004.py --output <空の出力先>`。親processが校正/生成/独立検査の合計60秒を制御し、成功後のみ公開する。CLIの正確な引数は`--help`を参照。保存sourceの再現には生成commit`1f69708f6406769a4436f4a8737f5c9777807af7`をcheckoutする。新しい環境での実行時間が同じになる保証はない。既存データを不用意に上書きしない。

ライセンスは独自生成データにCC BY4.0（権利の及ぶ範囲）。[既存ライセンス方針](../../docs/licensing.md)に従い、数学的事実への追加制約を課さない。
