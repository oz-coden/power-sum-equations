# 限定的な証明書と独立検査器

目的は必要条件の正当性を、生成器の内部状態を信頼せず再検査すること。生成器/検査器分離は既存の証明検査研究に広く存在する [R042]。本Phaseで一般の証明システムを構築したとは主張しない。

## 外部契約と形式

機械スキーマは[condition-certificate.schema.json](https://github.com/oz-coden/power-sum-equations/blob/main/foundation/checks/condition-certificate.schema.json)。JSON schema_versionは文字列`1`。共通欄はkind,request,evidence,condition,generation。検査結果は証明書へ自己申告として入れず、別のverification欄に保存する。

requestには方程式・定義域・原始性仮定を含み、一般DP型では法と各座標の閉区間bounds（nullなら全剰余）を含む。n,p,q,mは上限付き整数、cと端点は正規な10進文字列。検査器は**呼出側から独立に渡すexpected_request**と証明書内requestの型を含む完全一致を要求する。証明書内の問題だけを見て検査する運用はしない。

| 種類 | 証拠 | 検査される条件 |
|---|---|---|
| residue-reachability | 座標剰余、符号付きべき/gcd像、初期から最終まで全層 | 最終admissible_targetsとtarget_feasibleの完全一致 |
| sixth-unit-structure | mod8/9/7のべき表と非零単元マスク | 6次5対1・正域・原始という限定条件とT112の帰結 |

生成器はset畳み込みと組込みpow、検査器は密bytearrayと反復乗算を使い、`powersum`をimportしない。独立とは**実装経路が別**という意味であり、担当者の独立性・数学的カーネルの形式検証を意味しない。

## 保証の区別

- necessary_condition：任意の指定域の整数解は、この合同条件を満たす。
- local_obstruction：指定域の剰余像に対象値がなく、その指定域では解がない。全剰余なら大域的な合同障害、bounds付きならその箱への制限。
- global_existence_established：常にfalse。通過は解の存在証明でない。
- finite_search_coverage_established：常にfalse。整数候補の全探索を証明したものではない。

構造型は整数還元、原始性のgcd条件、べきの整除性、例外位置の和集合評価というT112の通常証明を信頼する。一般DPも剰余へ写すT110と原始性のT111が整数問題への橋渡しとなる。

## 拒否と信頼境界

欠けた層・余計な状態・偽の結論・法/定数/域/区間/原始仮定の変更・boolを整数に見せる改変等22種を拒否する。JSON重複キー、NaN、Infinityも拒否し、5MB・遷移数等の上限を設ける。JSON Schemaだけでは遷移の数学的意味は保証されないため、必ず意味検査を行う。資源上限超過は非可解性を意味しない。

Pythonランタイム・任意精度演算・検査器コード・スキーマの版を信頼する。悪意ある入力一般に対するセキュリティ監査や暗号学的証明ではない。後続の被覆証明書・再開証明書は別形式として設計する。
