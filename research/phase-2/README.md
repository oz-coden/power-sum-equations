# Phase 2：研究方針改訂・一般理論の拡張

状態：初回独立監査は**FAIL**。[7件の修正・自己検証](audit-remediation.md)を整備し、独立再監査へ提出する段階。本Phaseは未マージで、Phase 3へ正式移行していない。Phase 1は[確定記録](../phase-1/acceptance.md)の監査済み内容から開始した。

研究の第一目的を方程式の可解性に置き、存在側・非存在側・未判定領域の計算機的解明の三方向で進める。主域は非負整数、0^0=1を明示採用する。正整数版の既存成果を消去せず、解集合を型として区別する。

| 読む目的 | 資料 |
|---|---|
| 変更と結論 | [要約](executive-summary.md)、[正式な研究目的](research-direction.md)、[Phase 1監査対応](audit-response.md)、[Phase 2監査7件の修正](audit-remediation.md) |
| 数学的意味 | [仕様移行](definition-migration.md)、[解集合](solution-sets.md)、[T201～T221の証明](../theory/phase2-propositions.md) |
| 方程式横断の研究 | [伝播規則](propagation-rules.md)、[定数の可解集合](constant-sets.md)、[再導出試行](rederivation-study.md) |
| 結果の管理 | [保証とマップ](guarantees-and-maps.md)、[命題依存](dependencies.md)、[文献の統合](literature-integration.md) |
| 機械的検査 | [推論・証明書](inference-and-certificates.md)、[形式証明](formal-verification.md)、[検証報告](verification-report.md) |
| 今後の判断 | [ロードマップ](roadmap.md)、[実験数学・分析計画](experimental-mathematics-plan.md)、[限界](limitations.md) |

機械可読データは[初期マップ](../../datasets/phase-2/map.json)、[生成メタデータ](../../datasets/phase-2/metadata.json)、[命題グラフ](../references/propositions.json)。46セル・7断面は一般定理の例示であり、全パラメータを調査した結果ではない。一般規則は完全な命題と適用条件付きコードとして保持する。
