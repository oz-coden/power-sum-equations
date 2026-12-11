# 境界の保証・来歴・判定履歴

主31データセットと元の境界572行・中間判定・最終判定は変更しない。`boundary-guarantees.json`と`boundary-guarantees-manifest.json`を追加の保証層とし、初期242存在セルにH5内の実証人を一つずつ添付する。証人はorderedタプルを辞書順に列挙して最初に得たもの。全解集合を保存したという意味ではない。

各Subjectは非負整数・ordered・追加述語なしを明示し、全572セルにinitial/refined/finalの3ノードを保存する。各ノードは前段階のnode ID、状態、保証種別、理由、proof ID、元record、証人、有限高さ、追試の不発、元証人からの変換を持つ。1716履歴ノードとH7・R008・4追試の計6根拠ノードは固定の有向非巡回構造で、未知の根拠へ任意に遷移できない。

| 辺・参照 | 意味 |
|---|---|
| parent_id | 同じSubjectの直前の判定段階 |
| source_refs / inputs | データ来歴。元ファイルのbytes/hashと元recordを識別 |
| proof_ids / proof_catalog | 通常証明・保証規則への数学的参照 |
| reference_ids | 文献への引用関係 |
| transformation.source_node | 元の実証人と、項追加・左右交換の構成的対応 |
| finite_search.source_node | 完全な有限箱の保存記録。0件でも大域unknownを維持 |

Phase 2の申告済み数学的依存DAGは定理・規則の関係を表す。本層はそのproof IDを参照するが、引用、データhash、判定履歴を定理の論理的依存と混同しない。新しい汎用研究管理システムではない。

## 検証

画面は主ObservatoryのPhase4 manifest/row検証を再利用し、境界専用にSubject集合との一致、重複・対象外、572セルの完全被覆、圧縮/展開bytes/hash、行の生成SHA/input_hashを検査する。新保証manifestは元5入力と保証層全体をhashで束縛し、生成ソースの現bytesも照合する。

ブラウザのBigInt再計算は実際の次数・定数・非負性・項数・必要な有限高さに基づく。巨大な大域証人にH5を課さない。非存在は明示した法の到達集合、符号、T411の適用範囲を再検査する。既知状態をunknownへ戻すような不正遷移、有限不発を大域noにする更新、未知proof ID、不正な証人変換は拒否する。

画面が再計算する算術、保存された有限探索の完全性を保証する独立replay、通常証明、生成者認証は異なる。ブラウザだけで通常証明全体や探索の完全性を形式証明していない。hashは整合性検査であり生成者認証ではない。生成revisionのgit blobと現ソースの一致はPythonの再現検査でも照合する。

読込みは全入力と保証を検証した後だけ一括確定する。検証中・失敗時は旧snapshot、表、履歴、元データへのリンクを消し、理由と再読込み操作を表示する。不正状態のexport/save機能は提供していない。

## 再現

```sh
python -m verification.boundary_guarantees4
python -m verification.boundary_guarantees_checker
node verification/test_boundary4.cjs
python verification/browser_boundary4.py --browser-executable /path/to/chrome-headless-shell --output /tmp/boundary-browser
```

新しい保証層を生成する場合は、生成器と検証sourceを先にcommitしてから`--generate`を実行する。主データ生成SHAを新しいHEADへ付け替えない。統合runnerは元28工程に加え仮説意味検査、保証層再構成、別列挙checker、JS変異、補足漸化式有限検査を実行する。CIでは実HTTP/Chromiumによる正常572セルと異常fixtureも検査する。
