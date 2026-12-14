# 素数冪の漸化式と既存の公式

反例T410を含めた成立範囲を[T412の通常証明](https://github.com/oz-coden/power-sum-equations/blob/main/foundation/papers/theory/phase4-recurrence-supplement.md)に示す。独立監査中に示された導出は出発点とし、全像の分割・単元核の安定条件・唯一の例外を改めて論証した。

| 資料 | 原資料・版と確認箇所 | 本研究での扱い |
|---|---|---|
| R060 Mathar | [2017-11-10版PDF](https://oeis.org/A293482/a293482.pdf)、Definition5/式22、p.11 Conjecture6/式29を本文・画像で確認 | 記載条件e−k≥1への有限反例(2,2,3)を維持 |
| R061 Seraj | [2022公式頁](https://nntdm.net/volume-28-2022/number-4/730-743/)、[原PDF](https://nntdm.net/papers/nntdm-28/NNTDM-28-4-730-743.pdf)、Theorem1.1、Lemma2.2/2.3、単元像数 | 一般計数公式と像の分割は既知結果。特殊化・境界の整理と区別 |
| R062 Seraj | [2023原PDF](https://math.colgate.edu/~integers/x62/x62.pdf)、p.2 Theorem1、p.3 §2 Conjecture6の段落を本文・画像で確認 | 同じ漸化式を一般公式から導く旨と、指数0の項が生じる境界の適用条件を比較。論文全体を否定しない |

取得PDFのSHA-256：

- R060：`069d6b86c5b2177a394ccbe01a14e5d316d95a3c875be6a59da7b0fc6f53965c`
- R061：`d5a6ef5f60b97e8a897f6eef1ef1e1aead6e9ee6485c2ecdc0bbac90bcbe38c3`
- R062：`df19cc7a101a7eb729e34835778ddded4e53a2de06c524d2a987995029f4fb42`

I0は法1の像{0}の1種類である。T412ではD_eをU_e−pU_(e−1)へ還元し、正整数k、素数p、e≥k+1の範囲で唯一の例外(2,2,3)と、一律の安全範囲e≥k+2を示す候補を構成した。次数0、任意合成法、任意の初期指数へ拡張しない。

有限検査は元監査の173条件を同じ範囲で再現し、指定11素数・k≤24・e≤16・法≤65536の1704像条件、217漸化式条件へ拡張した。新しい一般公式との照合1380件も不一致なし。これらは通常証明の有限補助であり、唯一性を有限検査から結論していない。主31データセット143329行へ追加・二重計上しない。

2026-12-10に原稿名、Conjecture6、recurrence、correction、erratum、Seraj論文名を検索し、OEIS A293482/A052273と原論文を確認した。同一反例・修正条件の明記、Mathar自身の訂正版や正誤表は今回の確認範囲では確定できない。Ji Chungang2001、Korolev2010、Stangl1996は関連する参考文献として所在を確認した段階で、今回全文の再検証はしていない。

反例の正しさ、T412候補の正しさ、既報の有無、新規性、発見優先権は別問題である。既報が見つからないことを世界初・未報告の証明としない。
