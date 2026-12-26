# 研究テーマと再現用ID

題名から研究の定義・限界と証明に進める。表の右端は `python pslab.py check` や `experiment` に渡す固定ID。ディレクトリ名や研究の優先順位を表さない。

[公開論文と再現用データ](../publications/README.md)では、論文ごとに本文、版別 DOI、関連テーマ、検算コードをまとめた。公開版の計算は `python publications/check.py` で再現する。

## 整数解の存在と計数

| テーマ | 証明・条件 | データ | ID |
| --- | --- | --- | --- |
| [正整数の既知例](definitions/papers/README.md) | [定義](definitions/papers/formal-definitions.md) · [基本命題](../foundation/papers/theory/elementary-propositions.md) | [27例](definitions/data/known-solutions.csv) | `phase-0` |
| [計数と合同障害](counting/papers/README.md) | [閉形式と必要条件](../foundation/papers/theory/phase1-propositions.md) | [48有限箱](counting/data/comparison.json) | `phase-1` |
| [可解性の推論](inference/papers/README.md) | [対象集合と保証](../foundation/papers/theory/phase2-propositions.md) | [推論規則](../foundation/papers/references/inference-rules.json) · [判定表](inference/data/map.json) | `phase-2` |
| [有限探索の被覆と計算費用](finite-search/papers/README.md) | [探索の正当性](../foundation/papers/theory/phase3-propositions.md) | [13表・16,921行](finite-search/data/manifest.json) | `phase-3` |
| [剰余像・定数像と境界](finite-images/papers/README.md) | [有限像の公式](../foundation/papers/theory/phase4-propositions.md) | [31表・143,329行](finite-images/data/manifest.json) | `phase-4` |
| [三次方程式の最小高さ](cubic-height/papers/README.md) | [証明](cubic-height/papers/mathematics.md) · [完全探索](cubic-height/papers/finite-search.md) | [初期判定](finite-images/data/boundary-guarantees.json) · [2セルの更新](cubic-height/data/boundary-overlay.json) | `r4-001` |
| [順逆計算量と探索困難性](inverse-complexity/README.md) | [七つの問題と計算量](inverse-complexity/mathematics.md) · [分布と一方向性](inverse-complexity/distribution.md) | [整数探索と合同解数の比較](inverse-complexity/results.md) | `r4-002` |
| [三次方程式の差と解の構成](cubic-constructions/README.md) | [有限性と無限族・合同条件・符号](cubic-constructions/mathematics.md) | [高さと分布](cubic-constructions/results.md) · [ペル変換の初期解](cubic-constructions/seeds.csv) | `r4-003` |
| [固定差2と整数点](gap-two/README.md) | [局所判定と解数上界](gap-two/mathematics.md) · [直線と多項式の制限](gap-two/families.md) | [分布・反例](gap-two/results.md) · [全15代表](gap-two/points.csv) | `r4-004` |

## べき剰余と符号の配分

| テーマ | 検討の中心 | データ | ID |
| --- | --- | --- | --- |
| [素数冪の漸化式](catalogue/notes/power-residue-recurrence/README.md) | [日英ノートの主張と根拠](catalogue/notes/power-residue-recurrence/claims-and-evidence.md) | [原資料の版](catalogue/notes/power-residue-recurrence/source-inspection.json) | `phase-5` |
| [剰余像と符号分割の比較](residue-survey/papers/README.md) | [命題](residue-survey/papers/mathematics.md) · [平方の補足](residue-survey/papers/mathematics-addendum.md) | [48,040行](residue-survey/data/manifest.json) | `r3-001` |
| [加法的飽和と付値](saturation/papers/README.md) | [飽和の条件](saturation/papers/mathematics.md) | [35,088行](saturation/data/manifest.json) | `r3-002` |
| [符号分割の最適性](sign-splits/papers/README.md) | [反例](sign-splits/papers/counterexample.md) · [証明](sign-splits/papers/mathematics.md) | [3,677行](sign-splits/data/manifest.json) | `r3-003` |
| [位数3の格子と飽和](order-three/papers/README.md) | [被覆証明](order-three/papers/mathematics.md) · [極値の訂正](collisions/papers/correction-L01.md) | [23,825行](order-three/data/manifest.json) | `r3-004` |
| [格子点の衝突と素数冪](collisions/papers/README.md) | [有限交差公式](collisions/papers/mathematics.md) | [9,846行](collisions/data/manifest.json) | `r3-005` |
| [固定符号和の離散凹性](discrete-concavity/README.md) | [一般証明と位数9の反例](discrete-concavity/mathematics.md) | [入力条件](discrete-concavity/plan.json) · [6,985分割の再現](discrete-concavity/results.md) | `r3-006` |
| [べき乗和合同方程式の解数分布](residue-counts/README.md) | [二乗和と極値](residue-counts/mathematics.md) · [偶数項の同点条件](residue-counts/equality.md) | [数値例と反例](residue-counts/results.md) · [整数探索への応用](residue-counts/search.md) | `r3-007` |
| [均等方向の単調性と最小反例](signed-monotonicity/README.md) | [素数冪への還元と次数11以下の定理](signed-monotonicity/mathematics.md) | [欠落軌道と86,107分割の検算](signed-monotonicity/results.md) | `r3-008` |
| [固定符号和集合の最小失敗次数](first-failing-degree/README.md) | [35乗までの離散凹性と合成法の有限判定](first-failing-degree/mathematics.md) | [22,247局所条件と55列の積](first-failing-degree/results.md) | `r3-009` |

## データを読むときの注意

[命題と仮定](../foundation/papers/theory/README.md)から各証明へ進める。[データ辞書](catalogue/papers/dataset-catalogue.json)は有限探索と有限像の列の型・意味を説明する。 `python pslab.py compare` の行数は各実験の主表を合計したもの。補助辞書、境界の更新履歴、独立に実行する離散凹性・解数分布・単調性・最小失敗次数・順逆計算量・三次方程式の構成の検算は含めない。

CSVとJSONLは同じ表の別表現である。包含関係のある有限箱や、剰余環の分解で結び付いた行を独立標本と見なさない。計測時間と描画座標は近似値であり、巨大整数は元の十進文字列で照合する。

[仮説の更新と適用範囲](../guides/results.md) · [再現手順](../guides/reproduction.md) · [保存記録](../archive/README.md)
