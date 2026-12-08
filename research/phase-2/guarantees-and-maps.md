# 可解性・解個数マップの契約

マップは方程式だけでなく**対象解集合**へ保証を結び付ける。`Subject`はn,p,q,c、domain、zero_power、5述語、quotient、heightを保持する。nは次数mのコード表記。falseの述語は制限なし。スキーマは[subject-v2](../../verification/subject-v2.schema.json)、結果は[map-record-v2](../../verification/map-record-v2.schema.json)。

## 保証と表示

内部保証はlower（非負十進文字列）、upper（文字列またはnull）、infinite（bool）、structure（独立属性）。下界と上界は同時に保持できる。infiniteかつ有限upper、lower>upperは矛盾として拒否する。存在はlower>0またはinfinite、非存在はupper=0からだけ導く。未知upperを0へ読み替えない。

| 表示 | 濃度・構造の意味 |
|---|---|
| ○ | 指定集合が可算無限 |
| × | 空集合。保証upper=0 |
| N | 正確にN個。正確0は×と表示 |
| N↑ / N↓ | 少なくとも/高々N。両端があればN↑/M↓ |
| ＝ | この試作ではpermutation_trivialのみという構造。○＝等へ合成 |
| ？ | 照会した方法では存在または個数を確定できない |
| — | 未調査/対象外。内部statusで区別 |

`only_all_zero`、`only_zero_padded_cancellation`もstructureに保持し、＝へ自動的に同一視しない。＝だけで濃度を表さず、どの自明性かを記録する。未知の理由`method_inconclusive`と`open_in_cited_literature`は別。後者は出典付きの正域6次5対1に限定し、今回の全世界の文献網羅を意味しない。存在既知でも個数上界が未知ならN↑に留まる。

各セルはproof_id、reference_ids、必要条件、構成の説明、正確に検算した証人、検証範囲、新規性を持つ。永続データの外枠にはcell_idと更新履歴、生成実装SHAを付す。一般命題は[propositions.json](../references/propositions.json)に保持し、照会コードが適用条件を確認する。46セルだけが一般定理の有効範囲という設計ではない。

## 初期データの例

| 同じ式でも異なる集合 | 表示・保証 |
|---|---|
| x³+y³=z³、正域、無限域 | ×（FLT） |
| 同式、非負全解 | ○、構造は零を含む相殺族 |
| 同式、非負原始・順序付き | 2 |
| 同式、非負原始・同符号置換商 | 1 |
| 同式、非負・非零・相殺なし | × |
| x^m=y^m,m≥1、非負全解 | ○＝ |
| 同式、原始解 | 1＝ |
| x²−y²=1、非負域 / 正域 | 1 / × |
| 6次5対1、非負原始全解 | 5↑（単位相殺族） |
| 同式、正域の無限域 | ？（既存資料で未解決） |
| 同式、正域H≤8 | ×（有限の保証） |

## 軸と量化

[views](../../datasets/phase-2/views/degree-variables.md)には次数/変数数、p/q、次数/c、変数数/c、次数/pの5断面と、符号分割を∃/∀で束縛した2断面を作成した。省略パラメータはfixed、導出されるk=p+q、または明示した量化条件へ束縛する。例えばq=1固定の(k,n)表は全符号分割の主張ではない。

符号分割を量化する表では、∃の「どれかで可」と∀の「すべてで可」を区別し、可/不可/？を表示する。個数を異なる対象集合間で合算しない。各分割の濃度保証はmembersへ保存する。hidden parameter未指定の照会は拒否する。静的MarkdownはJSONの全ラベル・記号へ独立に照合する。

## 利用

```sh
python -m powersum.map_cli --n 3 --p 2 --q 1 --c 0 --primitive
python -m powersum.map_cli --n 3 --p 2 --q 1 --c 0 --domain positive
python -m powersum.map_cli --n 2 --p 1 --q 1 --c 9 --height 8 --quotient side
```

参照プロトタイプはn≤64,k≤8、直接箱は原則100,000候補まで。拒否/上限超過は数学的非存在でない。規則の網羅性や汎用定理証明能力を主張せず、適用できた保証と方法の限界を返す。
