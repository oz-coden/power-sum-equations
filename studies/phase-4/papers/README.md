# Phase 4：実験数学と数学的知見の獲得

Phase 3の監査済み基盤を使い、局所像、有限定数像、原像数、可解境界、順逆計算の実験と理論照合を実施した。自己検証の対象であり、新たな独立監査ではない。

- [Phase 3確定](acceptance-phase3.md)、[事前研究計画](research-plan.md)。
- [実測結果](results.md)、[実験仕様・再生成](experiment-spec.md)、[データ辞書](data-dictionary.md)。
- [数学的説明](mathematical-results.md)、[通常証明T401–T411](../theory/phase4-propositions.md)、[先行研究](literature-review.md)。
- [仮説・反例H401–H412](../conjectures/phase4-hypotheses.json)、[全域集計](../../datasets/phase-4/observations.json)。
- [順逆計算・探索費用](complexity-and-search.md)、[研究者向け操作](observatory-guide.md)。
- [検証報告](verification-report.md)、[限界・次の研究](limitations-and-roadmap.md)。

必須33,215セルを含む100,899剰余条件と追加実験を生成し、全体143,329行を独立算術で検査する。群構造・付値・CRTを統合した通常証明、公開原稿の記載条件への有限反例、有限境界の未判定領域を記録した。新規性・暗号的困難性は未確認。大規模未知解探索は別ゲートを維持する。

```sh
python analysis/serve.py
# Open http://127.0.0.1:8765/analysis/?phase=4
```

追加実装なしにデータ、ヒートマップ、原レコード、条件付きexportを利用できる。Phase 4 PRは独立監査までmainへマージしない。

[可解境界の更新](boundary-refinement.md)：初期32未判定を2へ縮小。理論、592704候補の追試、既知証人の伝播を分離する。[境界画面](../../analysis/boundary.html)。

## 独立監査対応

M01～M03の対応は[保証追跡](guarantee-tracing.md)と[対応報告](audit-remediation.md)を参照。R060の補足は[文献比較](recurrence-literature-followup.md)と[T412候補](../theory/phase4-recurrence-supplement.md)に分離する。自己確認は独立合格を意味しない。
