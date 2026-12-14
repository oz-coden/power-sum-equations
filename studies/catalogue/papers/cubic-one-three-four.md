# E(3,1,3,4)の合同条件

対象は非負整数a,b,c,dについてa³−b³−c³−d³=4。式中のcは基数名であり、Equationの定数パラメータ4と区別する。同値な左右交換はE(3,3,1,−4)である。Subjectの定義域・追加述語・商・高さは別に指定する。

## 有限箱と最小解

高さ20以下の完全探索では解がなかった。その後、[高さ34の証人と最小性の証明](https://github.com/oz-coden/power-sum-equations/blob/main/studies/cubic-height/papers/results.md)が得られた。初期の未判定2セルはこの式と左右交換に対応する。

## 必要条件と通常の根拠

1. 立方剰余mod9は−1,0,1。四つの符号付き立方剰余の和は−4～4であり、4 mod9を取るには和が4で、各項が+1でなければならない。従ってa³≡1、b³,c³,d³≡−1 mod9、すなわちa≡1 mod3、b,c,d≡2 mod3。
2. 全基数のgcdをgとするとg³が4を割るためg=1。
3. 正負の共通基数を相殺できるなら残る式の左辺は二つの非負立方の負和となり4に等しくない。従って相殺はない。
4. a³=b³+c³+d³+4からaは各負側基数より大きい。合同条件から全基数は正である。

これらは必要条件であり証人を構成しない。新しい大域非存在保証も与えない。mod9の全9⁴=6561組を独立列挙すると、適合81組が1の条件と一致する。Phase5の検査器で再確認する。gcd条件・相殺条件は通常の整除性・符号の証明であり、有限列挙だけに依存しない。

## 符号条件と既知の恒等式

R008の一般4立方恒等式による文献証人は、Phase4ですでに符号と基数を検査し他の境界へ伝播した。それを本式の証人へ無条件に読み替えない。三立方和・四立方和の一般の符号付き整数解も、正1項・負3項かつ定数4という符号制約を満たすか別に確認する。

根拠：[最終独立監査](https://github.com/oz-coden/power-sum-equations/pull/5#issuecomment-7591590695)第11節、[保存判定履歴](https://github.com/oz-coden/power-sum-equations/blob/main/studies/finite-images/data/boundary-guarantees.json)、[Phase4の文献伝播](https://github.com/oz-coden/power-sum-equations/blob/main/studies/finite-images/papers/boundary-refinement.md)。
