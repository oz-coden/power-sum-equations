# R3-002の有限剰余データ

正式生成sourceは`aefcb20eb2fa02ee6c779842aa82c5cc7ee329ee`、入力hashはmanifestを参照。全て非負剰余代表0..M−1、同次数、係数±1、ordered、追加述語なし。数学的対象は有限環であり、通常の整数解探索Subjectや次数上限契約を拡張していない。

| Dataset ID | 主行 | 内容 |
|---|---:|---|
| signed-main | 27720 | 420 familyのp+q≤10、全66分割の正確集合・密度・Δ・対称差 |
| saturation-main | 420 | τ₊・τ∃・τ∀、保存窓内の最大増減。閾値は完全frontierによる |
| signed-scout | 6750 | 450 familyのp+q≤4、全15分割。閾値は未計算 |
| signed-zero | 198 | 次数0・法2/8/27、p+q≤10。0^0=1、S={p−q} |

補助profilesは873行。全像と剰余ごとのfiberを保持し、mainの420行だけがp=0..τ₊の最小q frontierを持つ。scoutのnullは未計算、次数0のnullはどの項数でも非飽和という理由の違いをthreshold_scopeで管理する。

各表のJSONL gzipとCSV gzipは同じ行の別表現で、二重計上しない。主4表35,088行、補助873行、gzipは計10ファイル。度数・密度の分子分母は十進文字列、法・剰余・項数は最大256の厳密整数。density_approxのみ描画用の近似。欠損はnullのまま保持する。

[manifest](manifest.json)は完全な対象、圧縮/展開bytes、hash、source、入力を束縛する。[execution](execution.json)は校正・総費用・独立算術と資源制約を別記する。各workerにRLIMIT_AS=512MiB、親から60秒の共通deadlineを課し、不一致・上限超過なら正式出力を公開しない。既存の出力ディレクトリの上書きも拒否する。

今回の生成物は1,447,396 bytes（この説明文追加前）、実行は約5.69秒。RSS計測は生成157,260KiB・検査269,900KiBであり、VM上限と同じ指標ではない。wall値は単発観測である。

[データ辞書](../../research/r3-002/data-dictionary.json)、[観察案内](../../research/r3-002/data-guide.md)、[通常証明](../../research/r3-002/mathematics.md)、[付値補足](../../research/r3-002/valuation-gap.md)を併用する。再生成・checkerの手順は[研究記録](../../research/r3-002/README.md)に記載する。
