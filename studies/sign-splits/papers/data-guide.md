# データ辞書と研究者向け観察

原データは `datasets/r3-003/manifest.json` が示す2主dataset。CSV/JSONLは同じ内容の二表現なので重複加算しない。

|dataset ID|主行数|一行の意味|
|---|---:|---|
|families|1,134|一つの法と、正確な像が等しい次数群の完全加法profile|
|crt|2,543|一つの法・次数について、同じ符号分割でのCRT成分照合|

補助の `family-summary.csv` はfamiliesの読みやすい射影であり、新しい1,134主条件として加算しない。旧58主dataset・243,378行に対し、新2主dataset・3,677行を追加する。新しい主行数を、個別の符号条件数や未観察条件数とは呼ばない。

## families

|field|型|意味|
|---|---|---|
|record_id|string|安定ID `R33F-M-first_m`|
|modulus, m|integer|法と最小の保存代表次数|
|equivalent_degrees|integer array|固定有限範囲内で正確な像が一致する次数。全周期同値類の無限列挙ではない|
|image|integer array|厳密に昇順のべき剰余集合。種類数だけではない|
|tau_plus, tau_exists, tau_all|integer|完全frontierによる最小閾値。窓内推定ではない|
|frontier|integer array|index p=0,…,τ₊について最小q。p≥τ₊はq=0|
|sets_before_tau_all|array of string arrays|外側indexがk=0,…,τ∀−1、内側indexがp=0,…,k。16進整数のbit rが1ならr∈S(p,k−p)|
|failures|object|balanced、nondecrease、monotonicの反例となる総項数kの全リスト|
|block|string|事前指定discovery/confirmation。数学的依存を除去していない|
|domain, quotient|string|residue_ring / ordered（係数位置の契約。解タプルの列挙ではない）|
|complete, guarantee_kind|boolean/string|明示した有限profileの完全性。大域整数可解性とは別|
|implementation_sha, input_hash|string|正式生成sourceと入力束縛|

k≥τ∀の全分割は全剰余集合となるため、同じ満杯集合を無限に保存しない。完全frontierと飽和持続証明から復元する。巨大な集合bit整数は文字列で保存し、JavaScript Numberに変換しない。同じ正確像による次数の集約は原像数の一致を主張しない。このprofileは基数から剰余へのfiber数を保存・共有するものではない。

```python
import gzip, json
with gzip.open('datasets/r3-003/families.jsonl.gz', 'rt') as f:
    r = next(json.loads(line) for line in f if json.loads(line)['record_id']=='R33F-37-12')
p, q = 2, 2
bits = int(r['sets_before_tau_all'][p+q][p], 16)
exact_set = [x for x in range(r['modulus']) if (bits >> x) & 1]
assert exact_set == list(range(37))
```

## crt

`record_id=R33C-M-m`、`family_id`が対応するexact-image profile。`components`は素数冪成分ごとの正確image、三閾値、frontierを持つ。`intersection_frontier[p]`は各成分frontierの最大。`component_max_exists`と`product_exists`が異なればH01の反例となる。同一のmを全成分へ適用し、別々の最適分割を勝手に合成しない。

## 対象範囲

coreはM=2～160の各法について、A=max素因数指数とCarmichael λを使いm=1～A+λ−1を全計算する。5,496の次数・法条件。理論上はこのcoreにおける**全正次数**を被覆するが、異なる無限条件を全て個別計算したという意味ではない。

追加のM=169,175,243,245,256,343,350,375,625,3125では、m=2,4,6,8,10,12,20,24,42,60のみ（100条件）。これらの法で全正次数を被覆したとは主張しない。全体5,596条件を1,134正確像代表へ整理。保存到達集合269,135、元の保存次数へ展開した符号条件294,336。隣接balanced比較126,053は代表単位。CRT比較2,543は次数別。

## 観察条件

[4設定](presets.json)を[ツアー画面](https://github.com/oz-coden/power-sum-equations/blob/main/apps/viewer/r3-003-tours.html)から開く。いずれも旧R3-002データを使い、その完全数学検証barrierを維持する。新しいprofileを未検証で画面に混ぜない。

|設定ID|dataset|filter m/M|X/Y/色|行数|
|---|---|---|---|---:|
|counterexample-window|signed-scout|12/37|p/q/density_approx|15|
|five-power|signed-main|4/125|p/q/density_approx|66|
|seven-power|signed-main|6/49|p/q/density_approx|66|
|nonunit-gap|signed-main|2/125|p/q/density_approx|66|

元レコードは設定JSONのexpected_idsに全件記載。新規反例との対応は `R33F-37-12` と `R32S-scout-37-12-p-q`。最小純和の確認は窓外なので、画面ではなく新しい完全profile/短い再現コードを使う。

## 独立検査

`python verification/r3_003_checker.py --data datasets/r3-003`。反復乗算で固定範囲の全次数を直接計算し、周期削減の誤りを共有しない。純和を集合DP、混合を桁上がりしない整数多項式積で計算する。CSVとJSONL、正確集合、全frontier、最小閾値、Subject・来歴・被覆を比較する。

同件数異集合、誤閾値、異Subject、欠落dataset、欠落条件、真偽値型の変更をhash再束縛して拒否する回帰テストがある。hash検査だけを数学的検査とは扱わない。ブラウザは旧データの全数学検証を行うが、新規JSONL全件の再計算はCLI checkerの担当。
