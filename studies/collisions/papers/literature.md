# 先行研究照合（2026-12-12 JST）

[局所文献台帳](https://github.com/oz-coden/power-sum-equations/blob/main/studies/collisions/papers/references.csv)は既存の大域台帳・過去の版評価を変更しない。新規性・発見優先権は未確定。以下は閲覧できた原文と、書誌・検索索引だけを区別した記録である。

## 原文を確認した資料

- Cipra–Cochrane–Pinnerの著者PDF9頁を取得。Theorem2(a)、§4のpure/easyの量化、ノルム表示・核基底・幾何的証明を再照合した。掲載年2007、取得PDFのmetadata2009を混同しない。SHA256は`b8be670851d7afacc84f2f03341181bcd8fa164cbaf87590822d586c6182cc06`。本研究P04の境界計数は、既知の素数数値を合成法へ単に代入したものではないが、原著の幾何と強く関連する。
- Cochrane–Pinnerの著者PDF15頁を取得。定義と§4の負1表現を利用する既知構造を確認。SHA256`13e811423c8856051655ad1d4119831366798d62aec48e3c81627878a01b433e`。pure/easyと固定分割は区別する。版と掲載年の注意はR3-003文献補遺を維持。
- Alnaser–Cochraneの著者PDF8頁を取得。導入の純和数・CRTとLemma6のeasy定義を確認。SHA256`614c98f30a196f3d2fc44b5c2afc75982ae6f4866e821c2973e13b492d854895`。取得版式(2)の範囲・出版版/訂正照合という旧課題は未解消で、外部論文の誤りや訂正優先権を新たに断定しない。
- Thomson–Zhou, arXiv1205.5877v3を取得し§3、Theorem6と前後の定義を確認。SHA256`0f6593c86cb18c423347e512322ea6ddb47bb55093ba9ced0aff5ab696d988b1`。出版書誌はEuropean Journal of Combinatorics38(2014),61–78、DOI10.1016/j.ejc.2013.11.004を出版社ページで照合。原文のc≥d≥0、ρ²−ρ+1=0、無向六方向グラフの距離分布・直径floor((2c+d)/3)を、固定符号frontierと混同しない。

- Podestá–Videla, *Waring numbers over finite commutative local rings*, arXiv2212.12396v3（2023年6月版）を取得し、定義・Theorem4.3とその証明を確認。SHA256 `64d2caee77daf43cf7591edf9353d87a3db62469e46a9a412067ae0f6c1170e4`。同定理は次数と標数が互いに素であることを仮定し、純和数を剰余体と有向/無向グラフへ還元する。本研究のh≥2の単元像位数3では次数はℓで割れ、前提を満たさないため、そのままP05の証明に利用しない。

## Flahive–Bose原著

*The Topology of Gaussian and Eisenstein-Jacobi Interconnection Networks*, IEEE TPDS21(8)(2010),1132–1142、DOI10.1109/TPDS.2009.132。Crossrefの出版社登録書誌で題名・著者・巻号・頁を照合した。著者PDF候補`sites.science.oregonstate.edu/~flahivem/PDFolder/PaperFolder/quadraticnetworks1.pdf`と旧math.oregonstate.edu/別階層等は404。**原PDF全文は未取得**。

検索索引の原著断片にはTheorem27の導入・距離分布が残っているが、これを全文取得や原証明の読解と呼ばない。Thomson–Zhou Theorem6が同定理を引用・記述していることは取得原文で確認した。pure数とeasy数の区別に加え、グラフの「距離tの球殻」と固定(p,q)の「到達集合」が異なることが重要。

## 対応と未確認事項

EJ側のρを−zへ写すと、α=a+bρの商は本研究の核格子と対応する。無向の±生成元のグラフ直径はeasy数。純和は交互の三方向{1,−ρ,ρ²}の有向Cayleyグラフ、固定(p,q)は正負予算を別に制限した到達可能性である。二変数の距離/到達profileとして同値な既報がある可能性は残る。

Waring、fixed-sign sumset、Eisenstein lattice coverage、EJ distance distribution、directed Cayley digraph、three-generator/Frobenius digraph、bounded integer compositionsの語彙で検索した。得られた資料だけでは固定符号飽和の必要十分条件や本研究の全衝突式の既知性を確定できない。検索の不発見は世界初・未報告の証明ではない。

有限環のWaring研究で次数と環サイズの互いに素性を要求する結果を、49/14や343/98等へ外挿しない。Subocz/Small原著未取得も引き継ぐ。通常証明の妥当性、既知性、優先権、人間査読、一般形式化は別々の状態として管理する。

原PDFは権利上の再配布条件を確定していないため同梱せず、URL・版・hashだけを保存する。
