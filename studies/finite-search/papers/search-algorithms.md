# 完全探索：契約・正当性・費用

[通常証明T301–T307](https://github.com/oz-coden/power-sum-equations/blob/main/foundation/papers/theory/phase3-propositions.md)と[実装](https://github.com/oz-coden/power-sum-equations/blob/main/src/powersum/search.py)を対応付ける。最適化器はv2 Subjectの`contains`を共有する。独立検査器はpowersumをimportせず、繰り返し乗算、真部分集合、別の商判定で再列挙する。同じ実装の出力だけを相互照合していない。

## 対応範囲

m=0～64、k≤8、有限高さ、positive/nonnegative/integer、ordered/side/storage、全5追加述語に対応。0^0=1。全座標に閉整数区間を指定でき、Subjectの元の箱内であることを検査する。候補直積は2,000,000以下、べき推定幅4096bit以下。既存の独立Subject検査器は定数/高さの十進文字列4096桁以下。無限Subject、65次以上、上限を超える箱等は拒否する。数学的定義の上限ではない。

資源既定はwork 5,000,000、30秒、主要collection 200,000 entries。時間はcooperativeで、単一の整数演算やsortを中断するhard realtime制限ではない。entriesはtuple/tableの件数上限でありbyte単位のRAM制限ではない。任意の巨大入力のOOM耐性は未確立。基数表・到達集合の前処理も全時間に含む。上限停止した箱は未完了。

all/count/minimumは現在、全代表を保持してから集計する。count専用の省メモリ高速化は未実装。minimumは同じ完全箱の最小値を求める方式で、別の最小高さ順探索ではない。exists/oneは1証人で停止し、個数上界と全箱完了を出力しない。解がなければ完全走査で有限noを得る。

| 手法 | 被覆・保存 | 時間上界の目安 | 空間・前処理 |
|---|---|---|---|
| direct | 全直積から元の商代表を採用 | O(A^k·F) | べき表O(kA)、出力O(Zk) |
| mitm_hash | 中央分割、同一部分和の全リストを保持 | 期待O(k(A^ℓ+A^(k−ℓ))+J·F) | 両半分・hash O(k(A^ℓ+A^(k−ℓ)))＋出力 |
| mitm_sort | 左和とc−右和をsort、等値groupの全直積 | O(kL+L log L+J·F)、L=A^ℓ+A^(k−ℓ) | 半分・sort・group、同程度のメモリ |
| modular_dfs | suffix到達集合から不可能prefixを排除。非orderedなら側内昇順も強制 | 最悪O(kA^k·F)、到達集合O(Σ_M kM²) | O(Σ_M kM+kA+Zk) |
| symmetric | 側別の重複組合せ。orderedなら異なる置換を全展開 | sideはO(B(A,p)B(A,q)·F)、orderedは展開費用を含み少なくとも全出力規模 | 組合せ列挙＋distinct permutation集合＋出力 |

Aは座標値の種類数、Fは等式・述語・代表検査費用、Zは出力数、Jは等和部分タプル対数。座標ごとの箱ではA^rを対応する直積へ置換。hashの期待費用は敵対的な衝突の最悪保証ではない。実装の`contains`は全属性を計算するため、分解不能性の真部分集合検査にO(k2^k)を含む。述語falseでも現状この費用が生じる。表の単位操作モデルへ、整数のbit長Bに応じた加算O(B)、比較O(B)、乗算M(B)、べき表O(kA log(m+1)M(m log(H+1)))を掛けて評価する。Zが大きければ全出力列挙の費用が支配する。

T301はMITMとsortの被覆、T302は剰余排除、T303は商代表、T305は幅を保証する通常証明。プログラムの形式証明ではない。候補削減数は、同じambient ordered箱の候補総数から実際の全候補検査数を引いた値であり、等式不一致・商除外・剰余除外を同一の数学的効果と主張しない。modular_dfsには法ごとの「最初に排除したsubtree数」を保存し、各法の独立削減率の積は計算しない。

## 既存保証と比較

既存mapの正確数・非存在・FLT・平方差障害を独立比較の期待値に使う。保証済み領域は新解探索の対象から外せるが、本研究のアルゴリズム比較では再現性確認のため同じ箱を全方式で処理する。保証によるゼロ費用のskipと一般アルゴリズムの速度を混ぜて順位付けしない。

単調区間評価・branch-and-bound、外部記憶、固定長整数、CPU/GPU並列は設計候補。本研究の受入は5方式と独立再列挙の成立で、未実装方式に性能値を付けない。
