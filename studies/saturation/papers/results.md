# 加法的飽和と付値

## 実験範囲と事前登録

公開plan/仮説commit`88676298d0d8e5554ac984783cbe52de0eaeabf2`の後、source`aefcb20eb2fa02ee6c779842aa82c5cc7ee329ee`で生成した。発見用観察と初期証明を`1a1d6037f0b222db5692e600c7f6dc6e68409ee2`へ保存後、確認用資料を開いた。過去48,040行は観察済みのまま扱う。数学的に関連するCRT・周期・付値familyの分割を、統計的独立性や全知識の未観察証明とはしない。P07は確認観察後の導出である。

## 実験結果

| Dataset | 主行 | 完全な対象 |
|---|---:|---|
| signed-main | 27720 | 14次数×30法、p+q≤10の全66分割 |
| saturation-main | 420 | 同familyの三閾値。p=0..τ₊の全最小q frontier |
| signed-scout | 6750 | 6偶数次数、法2..100からmain法を除く450 family、p+q≤4 |
| signed-zero | 198 | 次数0・3法の全66分割 |

計35,088主行、補助873 profile、計10 CSV/JSONL gzip。14次数は1,2,3,4,5,6,8,9,10,12,16,18,24,32。素数冪18法と合成12法を含む。全範囲を完了、固定plan内の未実施は0。plan外の次数・法・高い総項数の全集合を完了したとはしない。

校正0.193秒、生成2.438秒、独立検査2.857秒、親で測る合計5.693秒。RSSピークは生成157,260KiB・検査269,900KiB。各workerのVMはRLIMIT_ASで512MiB以下、共通deadline60秒、保存1,447,396bytes・主35,088行で上限内。測定は一度の実行であり一般性能保証ではない。主行には旧R3-001と同じ符号Subject5,562行を含む。

## 数学的な結論

1. P01でτ∃≤τ₊≤τ∀≤M−1、全符号分割の飽和持続と完全frontierからの正確な最小値を証明した。次数0は別に扱う。
2. P02で固定p,qのCRT直積、τ∀の成分最大、τ∃の上下界と等号の必要十分条件を証明した。τ∃での存在量化とCRT成分の全称量化を交換しない。
3. P03/P04で零＋一cosetの全像数・混合増加量・三閾値を整理し、指定2冪/3冪familyへ適用した。h=1の例外を分ける。
4. P05でP06のm≥aを外し、偶数m・3∤m・a≥2なら三閾値(3,2,3)を証明した。純2項の正確個数には非単元N+Nが残る。
5. P07で付値の隙間から2冪・3冪の正偶数次数の鋭い三閾値を導出した。平方と四乗の違いも説明した。純和部分は既知の局所Waring結果と一致する再導出である。
6. P06で周期削減に使える指標を「正確なRだけに依存するもの」に限定した。加法指標の最小周期がλと同じとは主張しない。

通常証明は[数学資料](mathematics.md)と[付値補足](valuation-gap.md)。一般命題の形式証明・人間専門家査読は未実施、数学的新規性と優先権は未確定。

## 観察・反例・未説明領域

平方式の全偶数次数拡張H03はm4/M8、R={0,1}で棄却した。和{0,1,2}、差{0,1,7}、増加0は平方の予測1と異なる。一般有限集合でのMSTD例は既知文献を再検算したもので、べき剰余の反例ではない。

発見用29,850符号行、確認用4,620符号行では負Δ、balanced非最大、balanced方向の減少は検出0。等密度異集合は各4,772/781行。420 familyでτ∀=τ₊、τ₊−τ∃は301 familyで0、119で1。168合成familyでτ∃の成分最大公式の反例は検出0。これらは有限支持で、一般命題は未判定のまま残す。

157 coset family、P07の130 family、CRTの168 frontierと11,088正確集合を有限補助検査で照合した。2冪の単独確認用法は固定していないため、2進familyの未観察保留予測の成功とはしない。easy Waringのδと本研究のτ∃の量化の違いも区別した。[仮説・反例台帳](findings.json)と[文献補遺](literature.md)を参照。

## 利用・検証・保全

[研究者向け案内](data-guide.md)の10保存条件から、全符号平面、三閾値、成分別CRT、非単元、反例へ戻れる。共通rendererと既存画面はbyte不変。新データでは全Subject・正確集合・完全frontierを検査してからsnapshotを公開し、異常時は表示と保存を止める。CSV全件一致は独立CLIで確認する。

旧54主dataset・208,290行を保全し、新規分と合計58主dataset・243,378保存行。旧668 pathのうち667がbyte不変、既存変更はCIへの3工程追加だけ。既存50工程を保持し、新5工程で55工程へ拡張した。Python174件、JS166群、Lean24補助命題、Z3の3モデルが成功した。新12意味変異、実HTTP10表示・620行export、barrier・異常時停止・正常復旧・遅れた応答の破棄を検査する。

保存実行source・tree・証拠は[検証報告](https://github.com/oz-coden/power-sum-equations/blob/main/studies/saturation/records/verification-report.md)へ記録した。

## その後の結果

[符号の選択による節約の反例](https://github.com/oz-coden/power-sum-equations/blob/main/studies/sign-splits/papers/counterexample.md)と、[単元像位数3の単調性の証明](https://github.com/oz-coden/power-sum-equations/blob/main/studies/discrete-concavity/mathematics.md)を参照。任意の位数での単調性は未判定である。
