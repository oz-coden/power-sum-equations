# 記法とデータ形式

| 記号・語 | 意味 |
|---|---|
| \(E(n,p,q,c;D)\) | 次数n、正符号p項、負符号q項、定数c、定義域D |
| \(s=p+q\) | 座標総数 |
| \(H\) | 基数の最大。空タプルでは適用外 |
| \(B\) | 本研究の閉区間上限。通常1≤基数≤B |
| \(W\) | c=0での共通べき和。高さとは別 |
| \(\ell\) | 素数。項数pと混同しない |
| primitive | 全基数のgcd=1 |
| cancellation_reduced | 両側の基数に共通項がない |
| MITM | meet-in-the-middle |

CSVはUTF-8、先頭行が列名、引用規則はRFC 4180に準じる。整数列は10進文字列として読む。`x_json`,`y_json` は**10進文字列のJSON配列**であり、JSON数値配列ではない。`normal_form` はキーx,yを持つcompact JSON。参照IDの複数値はセミコロン区切り。真偽列は `true/false`、原始性適用外は `not_applicable`、不明な書誌・年は空欄。

`exact_verified` は本プロジェクトの検算器が等式と関連メタデータを検算した意味であり、最小性・優先権・先行探索の完全性を証明した意味ではない。`kind=validation_fixture` は境界や誤正規化を検査する例で、非自明原始解の発見リストに混ぜて件数を報告しない。

このデータ契約はn=0でも正基数に限定し、0^0の評価を拒否する。空タプルのheightは空欄、JSON報告ではnull。正規化の詳細は [formal-definitions.md](../research/phase-0/formal-definitions.md)。
