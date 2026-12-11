# R3-002 — 符号付き加法構造と局所飽和

R3-001を[正式確定](acceptance-r3-001.md)した後の個別研究。一般化べき乗和方程式の局所障害を、正確なべき剰余像と符号分割から理解する。局所飽和は大域整数可解性の十分条件ではない。

## 主な数学的成果

- [通常証明P01～P06](mathematics.md)：τ∃≤τ₊≤τ∀≤M−1、全分割の飽和持続、完全frontier、固定符号CRT、零＋cosetの正確公式、P06の仮定の分離、周期再利用の条件。
- [付値の隙間P07](valuation-gap.md)：2冪・3冪の正の偶数次数について鋭い三閾値を導出。平方・四乗の例外も証明する。これは保留データ観察後の説明であり事前仮説の盲検成功ではない。
- P05の平方公式を他の偶数次数へそのまま広げる仮説を、4次・法8の正確集合で棄却。
- 一般の符号混合での減少・balanced最大性・τ∃の普遍CRT最大公式は未判定。今回反例がないことを一般証明としない。

新規性・優先権・人間専門家査読・一般形式証明は未確定/未実施。[局所命題索引](result-registry.json)で通常証明、有限反例、観察後導出を区別し、既存56命題・121主張等の大域台帳は変更しない。

## 実験と研究者向け入口

固定420 main family（14次数×30法）と450 scout family、次数0の3対照を生成した。主4 dataset・35,088行、補助873 profile。全主行とprofileは別実装の反復乗算・集合DPで照合した。旧R3-001と同じ符号Subjectを5,562行含み、旧Phase3/4との追加重複もあり得る。新規保存行数を未観察の新規条件数と呼ばない。

- [実験前固定plan](plan.json)、[仮説固定](hypothesis-freeze.json)、[発見用観察](discovery-observations.json)、[確認用観察](confirmation-observations.json)。
- [観察結果・仮説状態](findings.json)、[再現・限界・次の研究](results.md)。
- [データ辞書](data-dictionary.json)、[研究者向け案内](data-guide.md)、[10保存表示条件](presets.json)。
- [データと来歴](../../datasets/r3-002/README.md)、[追加文献](references.csv)、[文献との関係](literature.md)。

```sh
python verification/import_r3_001_history.py
python analysis/serve.py
# http://127.0.0.1:8765/analysis/r3-002-tours.html
```

既存Observatoryの描画器をbyte不変で利用する。新規データ専用の検証barrierを通過してから表示・保存する。10表示条件には、全符号平面、三閾値、CRTの成分別比較、非単元寄与、反例、次数0を含む。

[検証報告](verification-report.md)と[保存証拠](../../verification/evidence/r3-002/README.md)を併せて確認する。

## 再現

```sh
python verification/r3_002_checker.py --data datasets/r3-002
python -m verification.r3_002_research
python -m unittest verification.test_r3_002 -v
node verification/test_r3_002.cjs
python experiments/analyze_r3_002.py --block discovery
python experiments/analyze_r3_002.py --block confirmation
# 新しい空ディレクトリへ正式再生成（生成元commitのソースを使用）
python experiments/r3_002.py --output /tmp/r3-002-reproduction
```

正式生成元は `aefcb20eb2fa02ee6c779842aa82c5cc7ee329ee`。生成用5 sourceは同commitとbyte一致することを要求する。planと仮説はそれより前の公開commit `88676298d0d8e5554ac984783cbe52de0eaeabf2` に固定した。発見用の観察と最初の通常証明は `1a1d6037f0b222db5692e600c7f6dc6e68409ee2` で保存し、その後に確認用報告を作成した。これらのGit記録は内容と公開順序の証拠であり、提案者の全知識や統計的独立性の証明ではない。

総60秒・各worker仮想メモリ512MiB・保存50,000,000 bytes・主50,000行を維持した。今回の校正・生成・独立検査は合計約5.69秒。通常CIは新規生成を繰り返さず、保存データと新旧検証契約を検査する。
