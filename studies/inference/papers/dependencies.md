# 命題の依存関係と無効化の影響

[propositions.json](https://github.com/oz-coden/power-sum-equations/blob/main/foundation/papers/references/propositions.json)は既存94主張、旧P01～P05、T101～T116、新T201～T221、既知四平方K201を含む137ノードを持つ。安定ID、全文、仮定、結論、方程式族、対象集合、証明依存、方法、出典、形式/計算検査、新規性、例外を保持する。旧主張の空のuncertainty由来欄は「未登録」であり、反例が存在しないことの証明ではない。

方向は「この結果が依存する親」をdependenciesに列挙する。T214→C001はFLTの既知定理を用いたことを隠さない。T221→K201は四平方定理への依存。対してT211は平方差の既存分類を仮定せず直接証明する。v1の証明手法を適応しただけの参照はrelated_legacy_proofsとし、異なる域へ旧定理を無条件適用する証明依存とは分ける。

同値関係はlogical_equivalencesへ保存し、証明依存の両方向辺にしない。命題の既知の同値性と証明が循環していることは別問題である。

```sh
python pslab.py stage phase-2 --out build/dependencies
cd build/dependencies
python -m verification.dependencies C001
```

C001を無効化した例ではC001、C059、C085、T109、T214が影響する。これは記録済み依存からの影響集合であり、照会エンジンのコードを自動的に書き換える機能ではない。結果訂正時は影響集合を再評価し、該当する保存セル・規則の利用を止めて再検証する。

DFSによる循環検査と逆向き到達閉包を、生成側と別のartifact検査側で実施する。未申告の依存や、名前の異なる実質同値命題を使った隠れた循環まで自動判定することはできない。再導出試行では、元の定理を仮定していないかを通常証明でも確認する。

## 監査後の依存点検と成果物の逆引き

T202→T201/T204、T210→T205/T206/T208/T209を明示した。他にも、T109→T101、T116→T106、T209→T204、零項の属性を利用する命題→T219等を点検した。正域の旧命題を異なる域へ直接適用していない参照は、related_legacy_proofsへ分ける。T217の非負6次の単元数部分には自己完結した証明を追加した。

[dependency-review.csv](https://github.com/oz-coden/power-sum-equations/blob/main/foundation/papers/references/dependency-review.csv)は旧16・新21の全37命題について、使用する証明前提、本文中の参照、対比・境界説明等の非前提参照を記録する。[inference-rules.json](https://github.com/oz-coden/power-sum-equations/blob/main/foundation/papers/references/inference-rules.json)は実装された16規則と通常命題を対応付ける。本文の参照一覧・命題台帳の全文との一致を検査するが、自然言語の意味を完全に機械判定したものではない。

```sh
python pslab.py stage phase-2 --out build/dependencies
cd build/dependencies
python -m verification.dependencies T201
python -m verification.dependencies T206
```

結果は影響する命題/主張、規則、MAPセル、図表のrow/column/member、推論/局所証明書を返す。生成データにも[dependency-impact.json](https://github.com/oz-coden/power-sum-equations/blob/main/studies/inference/data/dependency-impact.json)を保存し、再計算と照合する。T201の無効化はT202/C073へ、T206はT210/C081へ伝わる。引用来歴と数学的な証明前提は分け、訂正の影響集合を生成することと照会エンジンを自動停止することは区別する。

旧T108の空の属性条件は[現行補足](https://github.com/oz-coden/power-sum-equations/blob/main/foundation/papers/theory/legacy-clarifications.md)へ記録し、監査済み旧本文を履歴として保持する。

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

## 日本語と明示IDの参照レビュー

本文IDの抽出はUnicodeの単語境界を使わず、ASCII識別子の境界とASCII数字を明示する。対象はT/C/K/Rの3桁IDとPの2桁ID。`T999を用いる。`、`命題T201による。`、Markdownリンク・コード内のIDを抽出し、`AT201`、`T2010`、`T201_A`、異なる桁数を部分一致として扱わない。Phase 3で数値境界を補強し、IDの直前・直後がUnicode数字文字（`str.isdigit()`）である混合表記も抽出対象から除外する。例えば`T201１`、`P05１`、`T201٠`、`１T201`は参照を生成しない。構造化ID自体はASCIIのままで、日本語文字に接する正規IDは引き続き抽出する。未知IDは空白の有無にかかわらずレビュー検査で拒否する。

37命題のレビュー表には、本文中の全明示IDと、premise / related_method / comparison / counterexample / explanation / declaration / sourceの分類、根拠説明を保存する。見出しの自命題IDは除外し、C番号の主張ラベルはdeclarationであって証明前提ではない。本文に番号を明記していない数学的前提もproof_dependenciesの手動レビュー対象とする。

T202のT201は前提、T103は正域式との比較。T205のT219は属性の前提、T107は原始性を失う反例。T217のT110/T111/T112は関連手法と域の比較であり、新しい自己完結した証明の前提ではない。16推論規則にも依存根拠を記録する。、命題DAGの辺と16規則の依存集合は変更していない。機械検査はIDの完全な棚卸し、分類の排他性、既知ID、宣言DAGと前提分類の対応等を検査するが、分類理由そのものの意味的正しさは手動レビューである。

境界補足：漢数字の「一」「三」やローマ数文字は数字文字（isdigit）ではないため、日本語本文との境界として保持する。例：`T201一部`は正規T201を抽出する。全角・アラビア/インド・上付き数字等の混合IDは抽出しない。
