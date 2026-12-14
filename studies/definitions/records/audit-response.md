# Phase 0 監査対応と再監査の受入条件

> 当時の検査範囲と結果を記録した資料。現在の実行方法は[再現手順](https://github.com/oz-coden/power-sum-equations/blob/main/guides/reproduction.md)を参照。

状態：**READY FOR RE-AUDIT（修正担当者による自己検証）**。初回独立監査のCONDITIONAL PASSを新たな独立PASSへ更新したものではない。

対象は [PR #1](https://github.com/oz-coden/power-sum-equations/pull/1)、初回監査SHA `bdd8174c83ca90f5df8186e61a5331c563ea0ea2`、[独立監査コメント](https://github.com/oz-coden/power-sum-equations/pull/1#issuecomment-7487526892)。修正SHAと実際のGitHub Actions結果はPRの修正報告で固定する。Phase 1の実作業、未知領域の探索、クラウド実行は本対応に含まない。

## 必須指摘への対応

| 指摘 | 修正 | 数学的根拠・受入確認 |
|---|---|---|
| M01：分解不能性と相殺なし | 部分恒等式の定義を維持し、両側を合わせた添字集合の非空真部分集合と明記。含意を非自明な非空解に限定 | 共通基数の2項が真部分集合なら分解可能。全体がその2項なら自明等式となる。逆含意は2個のピタゴラス恒等式を連結した反例で否定 |
| L01：共通和と高さ | 正基数・固定パラメータ・n>=1・p>=1・q=1・c=0を明記 | x_i^n<=y_1^nと単調性からH=y_1、W=H^n。0次ではW一定でもHが変わるため適用不可 |
| L02：R004 DOI | DOIとDOI URLを正しい登録へ訂正。書誌の確認範囲を更新 | Crossrefの著者・題名・1967年・Mathematics of Computation 21(97)101–103に照合 |

定義の詳細・証明は [formal-definitions.md](https://github.com/oz-coden/power-sum-equations/blob/main/studies/definitions/papers/formal-definitions.md)、データ契約は [notation.md](https://github.com/oz-coden/power-sum-equations/blob/main/foundation/docs/notation.md)。既存主張IDは維持し、条件付き含意C049と高さ順C050を追加した。文献40件、主張50件、既知等式・検証用レコード27件となる。

## M01の境界と意味の保存

`indecomposable`は、恒等式を作る非空真部分集合が存在しないという述語そのものである。原始性・非自明性を定義に追加して別概念へ変えていない。

| 例 | 分解不能 | 相殺なし | 非自明 | 確認する点 |
|---|---|---|---|---|
| 1²=1² | 真 | 偽 | 偽 | 初回監査の反例。条件を付けない含意は使えない |
| 空和=空和 | 真 | 真 | 偽 | 真部分集合がないため空虚に真。高さ・原始性は別途適用外 |
| 2²=4（片側空） | 真 | 真 | 真 | 非原始・固定非零cの解を保持 |
| 1²+2²-1²=4 | 偽 | 偽 | 真 | 右側の全項を含む部分恒等式も許す |
| 1²+5²=1²+5² | 偽 | 偽 | 偽 | 全項相殺でも複数組なら真部分恒等式がある |
| 3²+4²+8²+15²=5²+17² | 偽 | 真 | 真 | 相殺なしは分解不能の十分条件ではない |
| 1⁰=2⁰ | 真 | 真 | 真 | 0次でも基数の多重集合による自明性と部分恒等式を区別 |
| 1⁰+3⁰-2⁰=1 | 偽 | 真 | 真 | 基数が異なっても正負の0乗が相殺する |

27行のCSV、その列、正規形、gcd処理、`verify.py`の受理条件は変更していない。分解不能性の列も追加せず、この述語による新たな除外を行わない。したがって定義の説明修正によって固定cの非原始解、自明解、空和、0次を失わない。

## L01の適用範囲

同じ固定問題でW=H^nが成り立つ条件と、その証明を記した。n>=1ではHの狭義単調関数なので、共通和と高さの大小・同値および同じ(X,Y)を使うtie-breakが一致する。原始性や相殺なしを新たな前提にする必要はない。

0次の((1),(2))と((1),(3))はともにW=1でHが2と3。さらに多項対多項では、1²+7²=5²+5²はW=50,H=7、6²+6²=6²+6²はW=72,H=6となり順序が逆転する。非零cでも2²-1²=3ではHが右基数と一致しない。これらを回帰検査に保持する。

## L02の確認記録

[Crossref登録メタデータ](https://api.crossref.org/works/10.1090/S0025-5718-1967-0220669-3)を2026-12-08 JSTに取得し、以下を照合した。

| 項目 | 登録内容 |
|---|---|
| DOI | 10.1090/S0025-5718-1967-0220669-3（登録の英字大小は同一識別子） |
| 著者 | L. J. Lander; T. R. Parkin |
| 題名 | A counterexample to Euler’s sum of powers conjecture |
| 出版年 | 1967 |
| 掲載誌・巻号・頁 | Mathematics of Computation 21(97), 101–103 |
| URL | https://doi.org/10.1090/S0025-5718-1967-0220669-3 |

1966年のBulletin短報のDOI `10.1090/S0002-9904-1966-11654-3`へ置換していない。書誌の訂正は原著全文の取得完了を意味せず、R004の本文全体未取得という制限は維持する。

## 検証

[check_definitions.py](https://github.com/oz-coden/power-sum-equations/blob/main/foundation/checks/check_definitions.py)は監査対応用の有限検査であり、本番探索器・Phase 1の変換APIではない。部分和DPと、別の累乗経路・添字mask全列挙を比較する。

| 検査 | 結果 |
|---|---:|
| 明示的な境界・反例の分類 | 16例 |
| n=0〜6、正基数1〜3、総項数0〜6の部分恒等式の2実装比較 | 49,756組で一致 |
| 上記の非自明な非空解における条件付き含意 | 48,972組で成立 |
| n=1〜6、p=1〜3、q=1、c=0の高さ順・共通和順 | 18問題で一致 |
| 既知等式・fixtureの受理維持 | 27/27 |

既存の5検証に新しい定義検査を加えた6本を`run_all.py`で実行する。CIにも定義検査を追加した。全件の実行結果・時刻・入力hashは [latest-report.json](https://github.com/oz-coden/power-sum-equations/blob/main/foundation/checks/latest-report.json)。初回監査で提供された独立Python参照コードとC++/GMPコードも、同一コードのまま修正後の入力へ再実行し、結果とコードhashを [audit-response-checks.json](https://github.com/oz-coden/power-sum-equations/blob/main/foundation/checks/audit-response-checks.json) に記録した。

初回監査コードは元の無条件含意の反例を引き続き出力する。これは維持した生の述語に対して正しい結果であり、修正後の条件付き含意を否定しない。修正後の前提と文書の適切さを独立に評価するのは次の差分監査であり、この再実行や修正担当者の追加テストを新たな独立PASSとしない。

## 未解決事項と次の受入

初回監査のAdvisory A01〜A04、世界最新の5対1探索境界、原著の未取得箇所、新規性、外部solverの性能、manifestの完全性検査は引き続き別課題である。今回の必須3件への対応だけで、それらを解消済みとは扱わない。
