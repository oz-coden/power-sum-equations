# 記法・対象集合・データ契約

| 記号 | 意味 |
|---|---|
| E(m,p,q,c) | 共通次数m、正負p/q項、定数cの方程式 |
| n | コードおよび正整数版の次数記号。本文のmと同じ |
| k=p+q | 総座標数。初期の定義ではsとも表記 |
| M、ell | 合同の法、素数。次数mと区別 |
| H | 非負の閉箱上限。主域は0≤基数≤H、正域は1≤基数≤H |
| height | 非空の最大基数、全零は0、空はnull。整数補助域は絶対値最大 |
| N,P,Q | 指定集合の順序付き全解数、原始数、同符号置換軌道数 |
| C_{m,p,q} | 定数cを動かした非負べき和の値像 |

v2は全非負基数に0^0=1を明示する。原始は非空gcd=1、非空全零はgcd0で非原始。空の原始性はnull。非零フィルタはany(base!=0)なので空も除外する。相殺なしは共通基数（0も含む）がないこと、分解不能は添字付き項の真部分ゼロ和がないこと。詳細と例外は[解集合](https://github.com/oz-coden/power-sum-equations/blob/main/studies/inference/papers/solution-sets.md)。

Subjectは版・零乗規約・式・domain・height・quotient・全filterを持つ。filter=falseは制限なし。保存用正規形は各側ソートとp=q,c=0時の側交換だけで、相殺・gcd除算・零除去を含めない。

永続CSVはUTF-8、RFC4180型の引用規則。厳密な基数・定数・大きな個数は10進文字列とし、JSONでもNumberに落とさない。n,p,q,M等の上限付き小整数とboolは厳格に区別する。Pythonのboolを整数入力として受け入れない。複数文献IDはセミコロン区切り。

[既知解](../../studies/definitions/data/known-solutions.csv)と[有限箱の計数](../../studies/counting/data/README.md)は正整数を対象とする。0次でも正基数のみ。x_json/y_jsonは10進文字列のJSON配列、空のheightは空欄/null。検算は最小性・優先権・過去探索被覆を証明しない。v2で0を許した再実験とは区別する。

マップの上下界・無限性・構造は別field。＝は現在permutation_trivialのみの表示で、他の零構造は専用属性に保持する。マップの非存在は必ず対象集合と箱/無限域へ束縛する。
