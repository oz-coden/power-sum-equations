# 可解性・解個数マップの契約

マップは方程式だけでなく**対象解集合**へ保証を結び付ける。`Subject`はn,p,q,c、domain、zero_power、5述語、quotient、heightを保持する。nは次数mのコード表記。falseの述語は制限なし。スキーマは[subject-v2](https://github.com/oz-coden/power-sum-equations/blob/main/foundation/checks/subject-v2.schema.json)、結果は[map-record-v2](https://github.com/oz-coden/power-sum-equations/blob/main/foundation/checks/map-record-v2.schema.json)。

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

`only_all_zero`、`only_zero_padded_cancellation`もstructureに保持し、＝へ自動的に同一視しない。＝だけで濃度を表さず、どの自明性かを記録する。未知の理由`method_inconclusive`と`open_in_cited_literature`は別。後者は出典付きの正域6次5対1に限定し、本研究の全世界の文献網羅を意味しない。存在既知でも個数上界が未知ならN↑に留まる。

各セルはproof_id、reference_ids、必要条件、構成の説明、正確に検算した証人、検証範囲、新規性を持つ。永続データの外枠にはcell_idと更新履歴、生成実装SHAを付す。一般命題は[propositions.json](https://github.com/oz-coden/power-sum-equations/blob/main/foundation/papers/references/propositions.json)に保持し、照会コードが適用条件を確認する。46セルだけが一般定理の有効範囲という設計ではない。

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

[views](https://github.com/oz-coden/power-sum-equations/blob/main/studies/inference/data/views/degree-variables.md)には次数/変数数、p/q、次数/c、変数数/c、次数/pの5断面と、符号分割を∃/∀で束縛した2断面を作成した。省略パラメータはfixed、導出されるk=p+q、または明示した量化条件へ束縛する。例えばq=1固定の(k,n)表は全符号分割の主張ではない。

符号分割を量化する表では、∃の「どれかで可」と∀の「すべてで可」を区別し、可/不可/？を表示する。個数を異なる対象集合間で合算しない。各分割の濃度保証はmembersへ保存する。hidden parameter未指定の照会は拒否する。静的MarkdownはJSONの全ラベル・記号へ独立に照合する。

## 利用

```sh
python pslab.py math map --n 3 --p 2 --q 1 --c 0 --primitive
python pslab.py math map --n 3 --p 2 --q 1 --c 0 --domain positive
python pslab.py math map --n 2 --p 1 --q 1 --c 9 --height 8 --quotient side
```

参照プロトタイプはn≤64,k≤8、直接箱は原則100,000候補まで。拒否/上限超過は数学的非存在でない。規則の網羅性や汎用定理証明能力を主張せず、適用できた保証と方法の限界を返す。

## 監査後の適用条件と公開検査経路

0次の有限計数はT201の商ごとの式を使う。A種類の基数からr個を選ぶ多重集合数B(A,r)により、sideはB(A,p)B(A,q)、正当に側交換できるstorageはM(M+1)/2。orderedのA^(p+q)を商へ流用しない。非零以外の追加述語は一般式の適用外であり、直接列挙できなければ未判定に留める。

T220は有限箱でも正/非負域に限定する。補助整数域の直接列挙は[-H,H]を使い、偶数次数で反対符号の基数を取り逃さない。列挙上限を超えた場合に、適用外の定理で上界0を返さない。

全符号分割を量化する場合、指定するパラメータはn/k/cだけとし、p/qの固定・軸指定との併用を拒否する。k=0でも空の一分割(p,q)=(0,0)を含む。独立view checkerが全k+1分割の一意な被覆と三値集約を検査する。

`verification.map_checker.check(record, expected_subject=None)`は公開検査入口であり、schema、厳密型、ID・文献の参照契約、通常定理の適用条件、結合保証、表示・未判定理由を検査する。外部のexpected_subjectを与えれば対象の完全一致も検査する。内部の`_check_semantics`は事前条件のある非公開実装であり、完全検査として直接利用しない。

```sh
python pslab.py stage phase-2 --out build/guarantees-and-maps
cd build/guarantees-and-maps
python -m verification.map_checker subject.json record.json
python -m verification.view_checker view.json
```

CLIは重複key・NaN/Infinity等を拒否する共通readerを使い、完全検査を呼ぶ。公開検査は参照先の台帳との整合を確認するもので、文献の全証明や実行履歴を認証するものではない。生の`merge_guarantees`にはSubjectを持たせていないため、呼出側は同一Subjectの保証だけを渡す。query内部はこの条件を満たす。

construction・verification・noveltyの説明用文字列を、数学的証明や実行履歴として認証するものではない。保証の検査対象は型付きSubject、実証人・適用条件から再計算した上下界/構造、参照契約、表示・状態である。

## 未判定と検証範囲

| 状態 | レコードの表現 |
|---|---|
| 未調査 | status=not_investigated、unknown_reason=not_investigated、確定claimなし |
| 対象外 | status=out_of_scope、unknown_reason=out_of_scope |
| 手法上の未判定 | existence=unknown、unknown_reason=method_inconclusive |
| 資源上限 | existence=unknown、unknown_reason=resource_limit。現実装は箱列挙を開始する前の上限検査であり、途中までの完全被覆を意味しない |
| 有限範囲の完全な非存在 | existence=no、upper=0、heightが有限。根拠は完全列挙またはその箱を覆う数学的障害 |
| 大域の数学的非存在 | existence=no、upper=0、height=null、適用可能な通常定理または障害が根拠 |
| 出典付き未解決 | unknown_reason=open_in_cited_literature、open_problemにclaim_id/reference_ids、出典と一致する大域Subjectだけ |

open_problemは全レコードに必須で、該当しなければnull。現在の出典束縛はC007の正域6次5対1・無制限・ordered・追加フィルタなしに限定する。高さ60の有限照会へ付けない。他の述語・商の同値性を別に証明せずに引用対象を広げない。このmetadata追加により旧v2マップは再生成するが、Subjectと旧証明書の版・意味は変更しない。
