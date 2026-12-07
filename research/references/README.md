# 文献・主張台帳

`references.csv` は原著・公式技術資料・公開実装の所在と読解範囲を記録する。`original_checked` が `indexed_*` や `publisher_metadata` のものは全文を読んでいない。空DOI/年は未確認または該当なしであり、架空の値で埋めない。

`claims.csv` は主張ID、内容、分類、適用条件、文献ID、根拠箇所、検証、未確実性、由来を結び付ける。プロジェクト内証明の根拠パスは `research/theory/elementary-propositions.md` を基本とする。文献に依存しない初等的な主張はreference_idsが空でもよい。

台帳は引用の量ではなく、重要な結論の追跡可能性を目的とする。本文未取得の資料は調査限界に残す。文献データの誤りが見つかった場合は、IDを維持して書誌と影響する主張を同時に修正する。
