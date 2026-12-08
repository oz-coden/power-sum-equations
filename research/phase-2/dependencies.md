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

## 監査後の依存点検と成果物の逆引き

T202→T201/T204、T210→T205/T206/T208/T209を明示した。他にも、T109→T101、T116→T106、T209→T204、零項の属性を利用する命題→T219等を点検した。正域の旧命題を異なる域へ直接適用していない参照は、related_legacy_proofsへ分ける。T217の非負6次の単元数部分には自己完結した証明を追加した。

[dependency-review.csv](../references/dependency-review.csv)は旧16・新21の全37命題について、使用する証明前提、本文中の参照、対比・境界説明等の非前提参照を記録する。[inference-rules.json](../references/inference-rules.json)は実装された16規則と通常命題を対応付ける。本文の参照一覧・命題台帳の全文との一致を検査するが、自然言語の意味を完全に機械判定したものではない。

```sh
python -m verification.dependencies T201
python -m verification.dependencies T206
```

結果は影響する命題/主張、規則、MAPセル、図表のrow/column/member、推論/局所証明書を返す。生成データにも[dependency-impact.json](../../datasets/phase-2/dependency-impact.json)を保存し、再計算と照合する。T201の無効化はT202/C073へ、T206はT210/C081へ伝わる。引用来歴と数学的な証明前提は分け、訂正の影響集合を生成することと照会エンジンを自動停止することは区別する。

旧T108の空の属性条件は[現行補足](../theory/legacy-clarifications.md)へ記録し、監査済み旧本文を履歴として保持する。
