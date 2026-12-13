# R3-003 — 符号最適性仮説の反証探索と一般理論

[R3-002を監査済みtreeで確定](acceptance-r3-002.md)し、符号選択と局所飽和を研究した個別成果。研究全体を新しい包括的Phaseへ変更するものではない。

**主要結果：H08「最適符号の節約は高々1項」は偽。** 法37・12次は(τ₊,τ∃,τ∀)=(6,4,6)、法127・42次は(12,8,12)。新規性・発見優先権は未確認。局所飽和は大域的整数可解性の十分条件ではない。

- [初学者向け日本語解説](beginner-guide.md)：余り、集合和、飽和から読む。
- [反例・最小性・短い再現](counterexample.md)：`python research/r3-003/reproduce_counterexample.py`。
- [通常証明P01～P07](mathematics.md)、[局所結果索引](result-registry.json)、[仮説間の含意](logic.json)。
- [事前固定plan](plan.json)、[発見段階の固定](discovery-freeze.md)、[発見用集計](discovery-observations.json)、[確認用集計](confirmation-observations.json)。
- [結果と限界](results.md)、[文献照合](literature.md)、[局所文献台帳](references.csv)。
- [データ辞書・観察案内](data-guide.md)、[新規データ](../../datasets/r3-003/README.md)、[4観察設定](presets.json)。
- [検証報告](verification-report.md)、[保存証拠](../../verification/evidence/r3-003/README.md)、[受入状態の追加記録](evaluation-overlay.json)。

## 研究結果の範囲

5,596次数・法条件を1,134の正確像代表へ整理し、269,135の正確な符号到達集合を独立算術で照合した。2,543のCRT照合を含め新2主dataset・3,677行。次数方向の過渡部分を保持する。core法2～160は証明済み周期によって全正次数を被覆し、追加10法は指定10次数だけを対象にする。

H08は29代表（保存次数への展開では68条件）で反証された。他の普遍仮説には今回の対象で反例がないが、一般証明はない。奇素数ℓでℓ−1が次数を割るクラスの三閾値、条件付きCRT gap上界、符号変換boundなどの通常証明を整理した。これらの新しい通常証明は実装担当者による確認であり、独立監査は未実施。

旧58主dataset・243,378行、過去の保証・未判定履歴・証拠・通常証明・UI・workflowは全てbyte不変。前研究P01～P07の独立AI通常証明PASSを、原レジストリを改変しないoverlayで関連付ける。人間専門家査読、一般形式証明、新規性・優先権の状態は変えない。

## 利用と再現

```sh
python analysis/serve.py
# http://127.0.0.1:8765/analysis/r3-003-tours.html
python verification/r3_003_checker.py --data datasets/r3-003
python -m verification.r3_003_research
python -m unittest verification.test_r3_003 -v
python -m verification.r3_003_preservation
```

図は標準Matplotlibで `python experiments/r3_003_figures.py` から再作成できる。正式再生成は生成元commit `ca17fc02bd92ac74aa0058932ae122556ee9f6ee` のソースを使用し、新しい空の出力先を指定する。校正・生成・独立検査の上限は総60秒、各worker仮想メモリ512MiB、保存50MB、主50,000行。今回の受理実行は約21.37秒、初回停止を含む実行試行合計も約29.91秒。性能検証・回帰・表示確認は研究実験の範囲拡張ではない。
