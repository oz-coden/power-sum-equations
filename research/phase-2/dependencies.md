# 命題の依存関係と無効化の影響

[propositions.json](../references/propositions.json)は既存94主張、旧P01～P05、T101～T116、新T201～T221、既知四平方K201を含む137ノードを持つ。安定ID、全文、仮定、結論、方程式族、対象集合、証明依存、方法、出典、形式/計算検査、新規性、例外を保持する。旧主張の空のuncertainty由来欄は「未登録」であり、反例が存在しないことの証明ではない。

方向は「この結果が依存する親」をdependenciesに列挙する。T214→C001はFLTの既知定理を用いたことを隠さない。T221→K201は四平方定理への依存。対してT211は平方差の既存分類を仮定せず直接証明する。v1の証明手法を適応しただけの参照はrelated_legacy_proofsとし、異なる域へ旧定理を無条件適用する証明依存とは分ける。

同値関係はlogical_equivalencesへ保存し、証明依存の両方向辺にしない。命題の既知の同値性と証明が循環していることは別問題である。

```python
import json
from powersum.maps import invalidate_dependents
nodes = json.load(open('research/references/propositions.json'))['nodes']
print(invalidate_dependents(nodes, ['C001']))
```

C001を無効化した例ではC001、C059、C085、T109、T214が影響する。これは記録済み依存からの影響集合であり、照会エンジンのコードを自動的に書き換える機能ではない。結果訂正時は影響集合を再評価し、該当する保存セル・規則の利用を止めて再検証する。

DFSによる循環検査と逆向き到達閉包を、生成側と別のartifact検査側で実施する。未申告の依存や、名前の異なる実質同値命題を使った隠れた循環まで自動判定することはできない。再導出試行では、元の定理を仮定していないかを通常証明でも確認する。
