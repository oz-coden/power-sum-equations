# Phase 2残存依存指摘の修正

> 当時の検査範囲と結果を記録した資料。現在の実行方法は[再現手順](https://github.com/oz-coden/power-sum-equations/blob/main/guides/reproduction.md)を参照。

対象は[独立再監査](https://github.com/oz-coden/power-sum-equations/pull/3#issuecomment-7525474314)が確認した`0daec6a9127ff7c109af07e599b97b0e05663052`。同監査はFAIL（Medium 1 / Low 1）であり、H01〜H04、M02、L01は解消を確認済みだった。本資料は修正担当者の実装・自己検証記録であり、新たな独立監査ではない。

## 修正と適用範囲

M01の成果物逆引きは、保証claimに加え、必要条件と出典付き未解決情報を種別・参照ID・元レコードのJSON Pointer付きで記録する。mapセルとview memberは同じ抽出規則を使う。必要条件の根拠訂正を、無関係な個数保証の否定へ昇格しない。

横断確認では、同じレコード内のreference_idsも保証/未解決情報の引用として別種に記録した。文献IDの照会は引用metadataの点検であり、数学的命題DAGを自動無効化しない。証明書内ID、セルID、実装commit等との境界は[依存仕様](https://github.com/oz-coden/power-sum-equations/blob/main/studies/inference/papers/dependencies.md)に一覧化した。

N-L01はASCIIの識別子境界と桁数で抽出し、空白なしの日本語・Markdown・コードに現れる未知IDも検出する。37命題の本文全IDを再照合し、前提・関連手法・比較・反例・説明・主張ラベル・文献の分類を記録した。16規則にも根拠説明を追加した。単なる言及を全て依存辺へ追加せず、既存のDAGと規則の依存集合を維持した。

## 反例と受入

| 入力 | 修正前 | 修正後の受入 |
|---|---|---|
| T217 → MAP042/MAP046 | 必要条件が索引にない | necessary_conditionとして該当fieldを検出 |
| T112 → MAP043 | 必要条件が索引にない | T112の必要条件を検出 |
| T108 → MAP043 | T112へのDAG到達後にmetadataを落とす | 逆閉包とT112の参照箇所を維持 |
| C007 → MAP043 | open_problemを追跡しない | open_problemとして検出 |
| T112 → MAP044 | 保証claimだけ検出 | guaranteeとnecessary_conditionを別に検出 |
| 有効な原始6次view | T217必要条件を追跡しない | row/column/memberと参照位置を検出 |
| T999を用いる。 | レビューを通過する | 未知IDとして拒否 |
| T999 を用いる。 | 拒否 | 引き続き拒否 |

修正前のclean checkoutによる結果と入力hashは[dependency-remediation-before.json](https://github.com/oz-coden/power-sum-equations/blob/main/studies/inference/data/dependency-remediation-before.json)に保存した。通常の再現入口は次のとおり。

```sh
python -m unittest verification.test_dependency_remediation -v
python verification/reproduce_dependency_findings.py --expect-fixed
python -m verification.dependencies T217
python -m verification.dependencies T108
python -m verification.dependencies C007
python -m verification.dependencies R006
```

旧対象を別checkoutに用意すれば、`reproduce_dependency_findings.py --repo /path/to/checkout`で修正前も再生できる。変更された保証エンジンを正解として参照する比較ではなく、各JSON Pointer、独立BFS、未知ID変異、有効な未保存viewを用いている。ただし修正担当者による自己検証である。

## 検証・再生成・来歴

旧38群に10群を追加した48 unittest群を統合検証に組み込む。旧10＋追加4コマンド群の構成は維持する。追加群は日本語/ASCII/Markdownの境界、未知ID、誤分類・欠落、全137始点の独立BFS、循環・未知親、必須map関係、有効view、引用の分離、schema参照field、位置の解決、不正な成果物参照、数学的内容の不変性、公開CLIを検査する。

生成実装と入力hashを固定して保存索引を再生成する。保存46セル・86保証、7断面/189 memberのレコード全体、証明書と通常数学命題は維持し、更新対象は依存索引・参照レビュー・検査コード・入力hash・実装来歴・履歴である。保護55ファイル、原27レコード、48完全箱と旧証明書も統合検証で保持する。Lean 16補題・Z3 3モデルは従来の範囲で再実行する。

最終HEAD、自己検証report、push/PR CI、READY判定はPRの対応報告と[検証報告](verification-report.md)へ記録する。自己検証成功は独立差分再監査への提出条件であり、mainマージ・Phase 3正式移行・大規模探索の許可ではない。

未確認事項は自然言語依存の意味上の完全性、Python全体の形式証明、任意の巨大入力の資源上限、SMT proof traceの別検査、世界探索端点・未取得原著、探索被覆・再開・停止、現在の計算資源・予算である。
