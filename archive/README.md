# 研究記録と訂正

[テーマ別の索引](../studies/README.md)は現在の結論を示す。ここでは、その結論をどの版と照合できるかを記録する。

- [研究ごとの記録](index.json)に、検討対象のコミット、統合時のツリー、レビューの参照先を保存している。パスは記録時点の版に属する。現行の配置は[登録情報](../registry/locations.json)を参照。
- [照合用の参照値](math.json)は主表のハッシュ、行数、列、命題IDを含む。集約値 `reference_sha256` は研究文書も対象とするため、文書の編集でも変わる。
- [保存証拠](evidence)には実行条件、測定、比較、表示結果を収録する。各研究の `records/` は検証時点の記録である。判定は記録した版と検査範囲に限られる。現在の検証方法は[再現手順](../guides/reproduction.md)に従う。

## 結論を読む際に必要な訂正と更新

| 対象 | 参照先と影響 |
| --- | --- |
| 定義と原始性 | [初期の訂正](../studies/definitions/records/audit-response.md)と[仮定の補足](../foundation/papers/theory/legacy-clarifications.md)。対象領域や相殺条件を省略しない |
| 推論と依存 | [証明書の反例と再検査](../studies/inference/records/audit-remediation.md) · [依存関係の訂正](../studies/inference/records/dependency-remediation.md) |
| 素数冪の漸化式 | [検証状況の変更](../studies/catalogue/papers/status-history.json) · [当時の証明](../foundation/papers/theory/phase4-recurrence-supplement.md) · [現在のノート](../studies/catalogue/notes/power-residue-recurrence/README.md) |
| 三次方程式 | [判定履歴](../studies/cubic-height/data/boundary-overlay.json)は変更した2セルと根拠を示す。[高さの照合の訂正](../studies/residue-survey/papers/results.md)は解集合を変更しない |
| 六角形の極値 | [原証明](../studies/order-three/papers/mathematics.md)の各線形形式の絶対値最大は対向する二頂点で達成される。[訂正と被覆への影響](../studies/collisions/papers/correction-L01.md) |
| 単調性と離散凹性 | [後続の証明と先行仮説](../guides/results.md)。有限検査だけで支持していた時点の記録を残している |

[AIによる数学レビュー](https://github.com/oz-coden/power-sum-equations/pull/16#pullrequestreview-6320575315)は離散凹性の通常証明と有限検算を対象とする。専門家査読、分野での既知性、新規性や優先権は別の評価を要する。

## 保存資料からの参照先

元のハッシュを保持している資料の一部は、検証環境の相対パスを使っている。GitHub上で読む場合は下表から参照先を開ける。手元では[保存資料の展開手順](../guides/reproduction.md#保存資料をたどる)で元の配置を再現できる。

| 参照元の README | 現在の参照先 |
| --- | --- |
| [archive/evidence/r3-002](../archive/evidence/r3-002/README.md) | [概要](../studies/saturation/papers/README.md) |
| [archive/evidence/r3-004](../archive/evidence/r3-004/README.md) | [execution.json](../studies/order-three/data/execution.json) · [verification-report.md](../studies/order-three/records/verification-report.md) |
| [archive/evidence/r3-005](../archive/evidence/r3-005/README.md) | [execution.json](../studies/collisions/data/execution.json) · [verification-report.md](../studies/collisions/records/verification-report.md) |
| [archive/evidence/r4-001](../archive/evidence/r4-001/README.md) | [概要](../studies/cubic-height/papers/README.md) |
| [foundation/formal](../foundation/formal/README.md) | [phase1-propositions.md](../foundation/papers/theory/phase1-propositions.md) · [formal-verification-study.md](../studies/counting/papers/formal-verification-study.md) · [formal-verification.md](../studies/inference/papers/formal-verification.md) |
| [foundation/papers/theory](../foundation/papers/theory/README.md) | [status-history.json](../studies/catalogue/papers/status-history.json) · [漸化式のノート](../studies/catalogue/notes/power-residue-recurrence/README.md) · [proposition-catalogue.csv](../studies/catalogue/papers/proposition-catalogue.csv) |
| [studies/collisions/data](../studies/collisions/data/README.md) | [beginner-guide.md](../studies/collisions/papers/beginner-guide.md) |
| [studies/counting/data](../studies/counting/data/README.md) | [licensing.md](../foundation/docs/licensing.md) |
| [studies/cubic-height/data](../studies/cubic-height/data/README.md) | [概要](../studies/cubic-height/papers/README.md) |
| [studies/finite-images/data](../studies/finite-images/data/README.md) | [data-dictionary.md](../studies/finite-images/papers/data-dictionary.md) · [results.md](../studies/finite-images/papers/results.md) · [experiment-spec.md](../studies/finite-images/papers/experiment-spec.md) · [observatory-guide.md](../studies/finite-images/papers/observatory-guide.md) |
| [studies/finite-search/data](../studies/finite-search/data/README.md) | [data-dictionary.md](../studies/finite-search/papers/data-dictionary.md) · [概要](../apps/viewer/README.md) |
| [studies/inference/data](../studies/inference/data/README.md) | [audit-remediation.md](../studies/inference/records/audit-remediation.md) · [dependency-remediation.md](../studies/inference/records/dependency-remediation.md) |
| [studies/order-three/data](../studies/order-three/data/README.md) | [plan.json](../studies/order-three/papers/plan.json) · [licensing.md](../foundation/docs/licensing.md) |
| [studies/residue-survey/data](../studies/residue-survey/data/README.md) | [概要](../studies/residue-survey/papers/README.md) · [data-guide.md](../studies/residue-survey/papers/data-guide.md) · [data-dictionary.json](../studies/residue-survey/papers/data-dictionary.json) · [r3_001-spec.json](../studies/residue-survey/experiments/r3_001-spec.json) · [presets.json](../studies/residue-survey/papers/presets.json) |
| [studies/saturation/data](../studies/saturation/data/README.md) | [data-dictionary.json](../studies/saturation/papers/data-dictionary.json) · [data-guide.md](../studies/saturation/papers/data-guide.md) · [mathematics.md](../studies/saturation/papers/mathematics.md) · [valuation-gap.md](../studies/saturation/papers/valuation-gap.md) · [概要](../studies/saturation/papers/README.md) |
| [studies/sign-splits/data](../studies/sign-splits/data/README.md) | [data-guide.md](../studies/sign-splits/papers/data-guide.md) · [plan.json](../studies/sign-splits/papers/plan.json) · [概要](../studies/sign-splits/papers/README.md) · [mathematics.md](../studies/sign-splits/papers/mathematics.md) |
