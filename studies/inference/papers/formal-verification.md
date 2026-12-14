# 形式証明の範囲

Lean 4.19.0、Stdのみで旧9補助命題を維持し、新しい[Phase2.lean](https://github.com/oz-coden/power-sum-equations/blob/main/foundation/formal/Phase2.lean)の7補助命題を検査した。

| 形式命題 | 数学的な接続 | 保証しない内容 |
|---|---|---|
| zero_power | 任意Natの0乗=1。0基数も含む | 研究上の規約選択そのものの正当性 |
| degree_zero_sum | Natリストの0乗和=長さ | 可算無限性や全ての解述語の計数 |
| append_sum | 二リストのべき和の加法性 | 型付きSubject/JSON/Pythonの合成実装 |
| zero_extension | n≠0で零リスト追加は和を保存 | n=0へは使えない |
| degree_map | (a^d)^n=a^(dn) | 写像の全てのgcd/述語保存 |
| scaling_power | (ta)^n=t^n a^n | 原始解の無限性 |
| square_difference_mod4 | Fin4の平方差は2 mod4でない | 任意整数への全橋渡しや平方差の十分条件 |

通常証明T201～T221と形式補題の対応を限定している。特に存在/非存在マップ全体、証明書パーサ、独立検査器、依存グラフ実装を形式検証したとはしない。

`#print axioms`を全7命題で確認し、必要に応じたpropext/Quot.sound等の標準基礎公理を報告する。独自公理、証明省略、unsafe/native_decideは使わない。旧9命題とZ3の3モデルも再実行する。Z3のUNSATはソルバ結果であり、そのproof traceを別に再生した証拠ではない。

```sh
POWERSUM_LEAN=/path/to/lean python verification/check_formal2.py
```

mathlibにある四平方・ピタゴラスの公式宣言は先行資料として確認したが、そのライブラリを今回ローカルでビルドしたものではない。今後は個数の全般的形式化より、零項追加・残り座標DP等の解落ちに直結する接続を優先する。
