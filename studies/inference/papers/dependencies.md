# 命題の依存関係と無効化の影響

[命題台帳](../../../foundation/papers/references/propositions.json)は各命題の仮定、結論、定義域、依存先と出典を記録する。

方向は「この結果が依存する親」をdependenciesに列挙する。T214→C001はFLTの既知定理を用いたことを隠さない。T221→K201は四平方定理への依存。対してT211は平方差の既存分類を仮定せず直接証明する。v1の証明手法を適応しただけの参照はrelated_legacy_proofsとし、異なる域へ旧定理を無条件適用する証明依存とは分ける。

同値関係はlogical_equivalencesへ保存し、証明依存の両方向辺にしない。命題の既知の同値性と証明が循環していることは別問題である。

```sh
python pslab.py stage phase-2 --out build/dependencies
cd build/dependencies
python -m verification.dependencies C001
```

C001を無効化した例ではC001、C059、C085、T109、T214が影響する。これは記録済み依存からの影響集合であり、照会エンジンのコードを自動的に書き換える機能ではない。結果訂正時は影響集合を再評価し、該当する保存セル・規則の利用を止めて再検証する。

DFSによる循環検査と逆向き到達閉包を、生成側と別のartifact検査側で実施する。未申告の依存や、名前の異なる実質同値命題を使った隠れた循環まで自動判定することはできない。再導出試行では、元の定理を仮定していないかを通常証明でも確認する。

## 種別と参照箇所を保つ成果物索引（index_version=2）

[独立再監査](https://github.com/oz-coden/power-sum-equations/pull/3#issuecomment-7525474314)のM01残存部分に対応し、mapレコードとview memberで同じ`record_references`抽出を使う。`map_cells[cell_id]`は参照オブジェクトの列、`view_members[file]`はrow/column/memberと`references`の列を返す。旧形式のID列や`proofs`列を受け取る利用者はこの版の型を確認する。

| kind | 明示的な参照field | 訂正時に再評価する情報 |
|---|---|---|
| guarantee | claims[i].proof_id | 当該保証claim。その参照箇所から結合への影響を評価する |
| necessary_condition | necessary_conditions[i].proof_id | 当該必要条件。別の個数保証まで自動的に偽とはしない |
| open_problem | open_problem.claim_id | 出典付き未解決情報の対象と分類 |
| source_citation | claims[i].reference_ids[j]、open_problem.reference_ids[j] | 引用・来歴。owner_kindで保証の出典と未解決情報の出典を区別 |

各項目の`reference_id`は直接参照されたID、`path`は元レコードを基準にしたJSON Pointerである。T108の無効化がT112を通じて届く場合も、該当fieldのIDはT112と記録する。`affected_nodes`は宣言DAGの逆閉包を返す。複数のfieldが同じIDを使う場合も参照箇所を落とさない。

T217からMAP042/MAP046の必要条件、T112/T108からMAP043の必要条件、C007からMAP043の未解決情報を検出する。MAP044ではT112の保証と必要条件の両方を別に記録する。T201/T206を含む7始点の保存索引を再生成し、回帰では保存7断面以外の有効な原始6次viewも調べる。

文献ID（例R006）も照会できる。この場合は`changed_source_ids`と引用箇所を返し、命題台帳の`source`は`node_source_citations`へ記録する。文献の訂正から全命題を自動的に数学的に偽とする辺は追加しない。DAGノードの無効化と引用の点検を分け、どちらの場合も`automatic_disabling_performed=false`とする。参照先の未知IDは黙って無視せず拒否する。

### 構造化参照の点検範囲

map-record-v2.schemaの外部ID fieldはproof_id、claim_id、reference_idsであり、上表で全てを扱う。view固有の軸・fixed・述語には追加の証明IDはなく、memberレコードを同じ規則で抽出する。新しいschemaのID fieldを追加した場合に、この棚卸しを更新する回帰テストを設ける。Subjectや保証の数値、boolean属性は依存IDではない。

推論証明書のruleは16規則の台帳を通して追跡し、局所証明書はT217へ対応する。証明書のnode id/parents/rootは同一証明書内の構造であり、公開検査器が欠落・循環・外部Subject束縛を検査する。セルのcell_id、historyのimplementation_commit、生成metadataのhash/path、generationの説明文は識別・来歴情報であり数学的依存辺ではない。元の履歴とhashは別のartifact検査で照合する。

説明用の自然言語を解析して全ての意味上の依存を発見する機能ではない。引用文字列を証明前提へ無条件に変えず、外部来歴を認証したとも主張しない。

## 証明本文と推論規則

証明に明記された命題番号と文献番号を台帳に照合する。たとえば「T201による」のように日本語が続いても番号を識別する。本文で比較のために言及する命題がすべて証明の前提になるわけではない。証明の依存先は `dependencies` に記録する。[規則台帳](../../../foundation/papers/references/inference-rules.json)の規則名は検証器が実装する規則と照合する。
