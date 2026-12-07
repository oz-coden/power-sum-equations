# Phase 1：数学的構造・必要条件と検証基盤

状態：実装担当者による自己検証版。独立監査前。Phase 1のmainへのマージは独立監査を経て判断する。

本Phaseは、存在性と分布を比較するための定義、証明付きの初等的性質、有限合同条件の生成と別実装による検査、小規模完全実験を整備する。6次5対1は重点事例であり、その解の発見を成功条件にしない。

| 内容 | 文書 |
|---|---|
| 結論・範囲 | [要約](executive-summary.md)、[限界](limitations.md) |
| 問題・解の分類 | [方程式分類](equation-classification.md)、[計数関数](counting-functions.md)、[境界ケース](boundary-cases.md) |
| 数学的証明 | [構造](structural-properties.md)、[変換](transformations.md)、[T101–T116の証明](../theory/phase1-propositions.md) |
| 次数と分布 | [次数と変数数](degree-variable-relationship.md)、[ヒューリスティック](distribution-heuristics.md) |
| 必要条件 | [合同理論](modular-theory.md)、[生成](modular-condition-generation.md)、[合成](modular-condition-composition.md)、[6次重点解析](sixth-power-analysis.md) |
| 保証と実験 | [証明書](certificate-design.md)、[形式証明](formal-verification-study.md)、[比較実験](comparative-experiments.md) |
| 研究判断 | [研究課題・新規性](research-gap-update.md)、[検証報告](verification-report.md)、[Phase 2計画](phase-2-plan.md) |

Phase 0の定義は[確定記録](../phase-0/acceptance.md)を経て継承する。文献R・主張C・命題T・実験EXPのIDは文書とデータを結び付ける。参照台帳は[こちら](../references/README.md)。
