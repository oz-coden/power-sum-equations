# 実験仕様と再生成

> 現行の入口は [pslab.py](https://github.com/oz-coden/power-sum-equations/blob/main/guides/reproduction.md)。以下の旧構成のパスは実行用の論理名で、保存当時の操作例を含む。

Python3.12+、通常生成は標準ライブラリのみ。実験実装は先にcommitし、manifestのimplementation_shaに束縛する。再生成では新しいHEADになるため来歴・hash・測定時間は変わり得る。数学的な集合・個数を独立checkerで比較する。

```sh
python experiments/phase4_residues.py --output datasets/phase-4
python experiments/phase4_research.py --data datasets/phase-4
python -m verification.phase4_observations
python verification/phase4_residue_checker.py
python -m verification.phase4_research_checker
python -m verification.phase4_observations --check
```

保存済みデータを検査するだけなら生成の3コマンドを実行する必要はない。生成先へ既存データがある場合は専用ディレクトリの版を揃える。正式データは2生成stageを順に実行した単一revisionであり、途中失敗した出力を完成版として用いない。

べき剰余生成器は、単元群の座標、付値層、CRTにより全像とfiberを作る。独立checkerは全x=0..M−1に対するpow(x,m,M)のCounterを使う。単元群の公式を期待値として共有しない。全100899条件を直接照合し、群計算と同じ誤りの共有を減らす。数学的証明はT401–T404を別に保持する。

符号付き像はRの和差を段階的に計算し、独立側は直接べき集合からboolean到達配列を更新する。全群への飽和後は非空集合との和が全群であるため停止できる。m0の像は常に一要素で、正次数の零追加を適用しない。

有限定数像は全タプルを列挙し、cごとに個数、最小高さ、商代表、全5述語の共同bitmaskを保存する。別実装ではべき乗を反復乗算し、部分集合ゼロ和・gcd・多重集合を直接評価する。全零・空タプルも含む。空タプルの高さはnull。

費用は40Subjects×4方式×3反復、warmup各1回。探索の前処理/べき表/部分和/照合は既存resultのphases_secondsに保存し、独立replay、JSON保存、合同条件生成/検査も別測定する。合同証明書は法4/7/8/9の比較用検査、実探索のsuffix枝刈りはresult.moduli（既定7/8/9）。これらを同一の証明対象とみなさない。探索全体の検証に使うcheckerは有限箱の独立replayである。

時間値はperf_counterの秒、forwardは100回平均、peak_python_bytesはtracemallocの探索中peakでOS RSSとは異なる。OSの最大RSSはmanifestにKiBとして記録。通常CIでは保存データの算術・来歴を検査し、性能値の再生成や高速性の閾値を課さない。
