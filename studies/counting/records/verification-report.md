# Phase 1自己検証報告

> 当時の検査範囲と結果を記録した資料。現在の実行方法は[再現手順](https://github.com/oz-coden/power-sum-equations/blob/main/guides/reproduction.md)を参照。

判定：**READY（Phase 2の設計・参照実装比較へ移行できる自己検証状態）**。独立監査前の担当者側判定であり、PRのマージや大規模未知探索の許可ではない。Phase 0は[確定記録](https://github.com/oz-coden/power-sum-equations/blob/main/studies/definitions/records/acceptance.md)の監査済み内容から開始した。

## 検査経路と範囲

| 検査 | 対象と合格条件 | 結果 |
|---|---|---|
| 既存厳密検算 | 27CSVレコード、19例と8fixtureを保持 | 27/27。別累乗経路でも一致 |
| Phase 0基礎・定義回帰 | 到達DP、単元パターン、相殺含意の前提、境界、高さ順 | 既存6スクリプト成功。監査済み定義を変更しない |
| 直積と再帰探索 | n=0～4,k=0～4等300問題の解集合・軌道重み・分解不能性 | 一致 |
| 0/1次閉形式 | H=0～4、k=0～5、全p分割、c=−8～8 | 1,785組で一致 |
| gcd計数 | 正次数・複数p/q/c、高さ2/4/6 | 108問題/高さの組で一致 |
| 変換 | 側交換の逆、保存正規形の冪等性、倍率、追加・相殺、固定cの変更 | 有限全検査に成功 |
| 合同証明書 | n=0～4,5種のp/q,m=2～7、原始制限 | 270証明書を全剰余直積と比較して一致 |
| 不正証拠 | 変更/欠落層・偽結論・仮定変更等22種 | 全件拒否。JSON重複/非有限数も3種拒否 |
| 区間と巨大整数 | 非一様・空区間・負域・10^100端点 | 別区間像と一致 |
| CRT | 法1～9の全剰余対 | 直接列挙と一致 |
| 重点条件 | 125例外配置とn=6,12,18・p=1～6の単元マスク | 下限と必要条件に一致 |
| 保存実験 | 48箱・289,448候補の全解集合/分類/法別および交差通過数 | 別再帰・反復乗算で全行一致 |
| 保存証明書 | 6ファイルのスキーマと意味・外部request | 全件再生成功 |
| CFF | 公式1.2.0のSHA固定スキーマ | 適合。公開pseudonymのみ |
| Lean | 4.19.0、9補助命題、各公理依存 | コンパイル成功、独自公理・証明省略なし |
| Z3 | 4.15.4、3つの単元数モデルの結論否定 | 全てUNSAT。証明トレースの別検査なし |
| 文書・台帳 | 47文献、71主張、27既存レコード、ローカル参照 | IDとリンクの整合検査に成功 |

14のunittest群と保存artifact検査は、同じ仕様に対する別の計算経路であり、人の独立監査ではない。形式命題は[評価](https://github.com/oz-coden/power-sum-equations/blob/main/studies/counting/papers/formal-verification-study.md)、通常の証明は[T101–T116](https://github.com/oz-coden/power-sum-equations/blob/main/foundation/papers/theory/phase1-propositions.md)へ追跡できる。

## 再現記録とCI

完全なローカル実行記録・結果・入力hashは`verification/phase1-report.json`。実験の実装SHAは`266103b04ec18b08b5d467c44a735c6fead898e9`、7ソースのhashを保存する。文書や追加検査を含むPR最終SHAはPRの実HEADで確認する。自己参照する最終コミットSHAをデータ内へ埋め込んで同じコミットを再生成する方式は採らない。

GitHub Actionsは同じ10段階の検証コマンドを実行し、その時点の自己検証報告をartifactへ保存する。CIの最終結果はPRの同一HEADに対する実行結果を参照する。この文書のローカルPASSをCI成功の代わりにしない。

Phase 0の元ファイル群と27レコードをマージSHAの内容とbyte単位で比較し、既存の文献・主張CSV行をprefixとして保存したことを確認する。過去のlatest-report.jsonは上書きしない。

## 完了条件への対応

| 条件群 | 成果物 |
|---|---|
| Phase 0確定・研究目的 | acceptance、README、research-policy、research-gap-update |
| 分類・計数・境界・変換 | equation-classification、counting-functions、boundary-cases、transformations、T101–T109/T116 |
| 次数・分布と既存研究 | degree-variable-relationship、distribution-heuristics、R041、T115 |
| 必要条件の体系・自動化 | modular-theory/generation/composition、T110–T114、powersum |
| 証明書・重点解析 | certificate-design、sixth-power-analysis、6証明書、別検査器 |
| 形式化・比較実験 | formal-verification-study、formal、comparative-experiments、48箱保存データ |
| 権利・引用・追跡 | LICENSE.md、LICENSES、CITATION.cff、台帳、docs |
| 回帰・CI・限界・次段階 | 本報告、workflow、limitations |

各群の自己検証用成果物を揃えた。新規性が確定した数学成果はない。局所可解から大域存在へ進む問題、一般の探索被覆証明、分散再開は未完了であり、Phase 1の完了をそれらの達成と同一視しない。
