# Phase 1監査対応と新方針の受入記録

> 当時の検査範囲と結果を記録した資料。現在の実行方法は[再現手順](https://github.com/oz-coden/power-sum-equations/blob/main/guides/reproduction.md)を参照。

元の[独立監査](https://github.com/oz-coden/power-sum-equations/pull/2#issuecomment-7499719812)はPASS、必須修正なし。Phase 1確定後、Lowと新しい研究判断を別の変更として実施した。

## Low L01

根本原因は`enumerate_residue_tuples`がgenerateと同じ正規request検査を通さず、primitiveをtruthinessで判定していたこと。文字列"false"は真となり、法2の正規falseで許す[0,0]を除外していた。

v1生成器と列挙器の入口を共通のvalidate_requestへ統一し、項目集合、式の厳密整数型、canonical十進文字列、domain、modulus、primitiveの厳密bool型、boundsを検査する。primitive="false"、0/1、null等を拒否し、正規の許可組は保持する。CLIのJSON読込も重複key/非有限数を拒否する経路へ変更した。

関連する候補フィルタにも厳密bool・法の型検査を追加し、iteratorの法リストを消費してしまわないよう固定した。旧証明書検査器は独立実装のままで不正入力拒否を維持する。新v2もsubject/requestの型を厳格に検査する。対象は検証入口であり、監査済み保存実験の数値を修正したものではない。

## 追加提案7件

| ID | 対応 | 証拠 |
|---|---|---|
| NP01 型付きマップ | 実装 | Subject v2、46セル、7断面。域/零乗/述語/商/箱を明示 |
| NP02 保証レコード | 実装 | 上下界・無限性・構造を分離、矛盾検出、別map checker |
| NP03 伝播・合成 | 証明と限定実装 | T204～T210/T218、16推論規則、19例 |
| NP04 一般命題と再導出 | 実施 | T201～T221、137ノードDAG、循環と影響範囲検査 |
| NP05 存在保証の拡張 | 実施 | 平方差構成、原始ピタゴラス族、四平方から任意定数4対1の系 |
| NP06 既存研究の取り込み | 実施 | 元47文献を含む50行のfield-integration、原文確認限界を保持 |
| NP07 第三者利用・新規性評価 | 最小例を実装 | map CLI、外部subject束縛checker、適用不能理由、先行比較の限定評価 |

これらはPhase 1の欠陥を遡って追加したものではない。監査提案の0^0拒否継続案に対しては、後の正式な研究判断でv2の0^0=1を明示採用した。変更の根拠と履歴は[仕様移行](https://github.com/oz-coden/power-sum-equations/blob/main/studies/inference/papers/definition-migration.md)。

## Advisory

A01（性能比較の集計費用の分離）は、今回の数学基盤を優先した再編によりPhase 3の受入条件へ明記した。旧単発計測を公平な高速化比較へ読み替えず、新たな性能記録を主張しない。A02（generation来歴は認証でない）は文書・新checkerのprovenance_authenticated=false・来歴文字列の改変受理テストで対応した。

本記録は作業担当者の対応評価であり、新しい独立監査結果ではない。
