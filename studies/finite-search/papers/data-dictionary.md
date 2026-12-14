# データ契約と再生成

> 現行の入口は [pslab.py](https://github.com/oz-coden/power-sum-equations/blob/main/guides/reproduction.md)。以下の旧構成のパスは実行用の論理名で、保存当時の操作例を含む。

[manifest](https://github.com/oz-coden/power-sum-equations/blob/main/studies/finite-search/data/manifest.json)を入口とする。正確なCSV/JSONLを決定的gzip（mtime=0）で保存する。Git上の容量を抑え、画面はブラウザのDecompressionStreamで読み込む。Pythonは標準`gzip`で読める。hashは**展開後JSONL**に対するSHA-256。性能と実行時刻の再生成はbyte一致を要求せず、数学的列の一致と各版の来歴を検査する。

```sh
python experiments/phase3_data.py --timings
python verification/check_phase3_data.py
python -m gzip -dc datasets/phase-3/constant-fibers.csv.gz > /tmp/constant-fibers.csv
```

正式生成はcommit済み入力で実行し、manifestのimplementation_shaとsource_hashesを実際のgit blobへ照合する。`--allow-uncommitted-preview`は試行用で、この来歴検査を省略するため正式受入/CIには使わない。

## 正規化されたmetadata

有効レコードは、manifestの`normalized_record_defaults`＋データセットentry＋行の明示値から解釈する。行の値を優先する。共通実装SHA、入力hash、実行環境、仕様、seed、圧縮、対象列はmanifestから逆引きする。seedは将来のサンプリング用識別値で、今回の生成は決定的な全列挙・固定入力で乱数抽出を行わない。

全行に計時を付けるのではなく、計測していない時間・CPU・プロセス最大RAM・費用はdefaultsのnull。性能行には実測秒と検索中のtracemalloc peak bytesがある。これをOS全体の最大RSSと同一視しない。課金費用は測定していない。欠損/nullを0に変換しない。

| 列・構造 | 意味・型 |
|---|---|
| record_id / experiment_id / raw_data_id | 安定した仕様内のID。別仕様なら新version。行番号だけを独立した研究結果としない |
| subject | v2の完全Subject。無い剰余familyはn/p/q/k/modulusを固定しcを量化する |
| n / p / q / k / H / modulus | 実装次数n=m、k=p+q。小さいJSON整数。Hのnullは大域/未設定で0とは異なる |
| c / count / lower / upper / minimum_height | 任意精度のcanonical十進文字列、または適用されるnull |
| scope / complete / guarantee_kind | finite/global、完了boolean/null、exact/bounds/infinite。列を一つの数値へ畳み込まない |
| predicates / quotient / domain | 型付き解集合の条件。fiberの本計数は非負・ordered・追加条件なし |
| side_count / storage_count / *_count | 同じ有限箱における商または追加述語別計数。複合述語の計数ではない |
| minimum_known_height / minimum_proven_height | 全下方箱を含む完全走査で見つかった場合の同じSubjectの最小高さ。該当なしnull |
| witness | 二側の基数リスト、全整数を文字列保持。厳密等式の根拠 |
| density_numerator / density_denominator | [-20,20]の41整数中、当該有限像に入る定数の数/41 |
| density_approx / mean_fiber_approx / reduction_approx | 可視化用近似。厳密な分子/分母または原記録も保持 |
| largest_internal_gap | 有限像を昇順に並べた隣接値間で欠ける整数の最大数。外側の無限区間を含まない |
| input_bits / output_bits | 固定入力基数の最大bit長 / |c|のbit長。箱上限のbit長とは別 |
| phases_seconds / *_seconds | 秒。前処理・検索・検査・I/O等の区別は比較資料を参照 |
| implementation_sha / input_hash | commit・仕様とsource hashの結合。生成者の認証ではない |

## データセット

| ID | 実際の対象と完全性 |
|---|---|
| power-residues | m=0～64、法2～32。各法の全基数剰余像 |
| reachable-residues | m=0～16,31,32,61,64、法4/7/8/9/16/25、k=0～4の全p/q分割。局所必要条件のみ |
| constant-fibers | m=0/1/2/3/4/6、(p,q)=(1,0),(1,1),(2,0),(2,1),(2,2)、H=1/2/4/6。全タプル像と全原像数 |
| finite-solvability | 同じ120family、定数[-20,20]の有限箱可解性・正確数。global noへ昇格しない |
| image-growth / fiber-frequency / constant-classes | 同じ全タプルデータの像・分布・法4/8/9への集計 |
| search-pruning / search-results | 8 Subject×5方式。生の全解結果と対応する候補評価数 |
| algorithm-performance | 8 Subject×5方式×3測定。ウォームアップ1回後。通常CIは再測定しない |
| forward-inverse | m=11～64と低次対照1/2/3/6。固定(2,3;1)、any/all/decision、単項整数根、支配条件付き正和対照 |
| forward-cost | 13次数×k=1/2/4×入力bit長2/4/8/16/32×3測定。100回の順方向評価を平均。逆算実験とは別 |
| accepted-map | 受入済み46セルの型付き保証をそのまま保持。unknownやinfiniteを0や有限数へ変えない |

tuple一様分布はcごとの原像数に比例し、cを区間内で一様に選ぶ方法と異なる。orderedの分布とside商の分布も重みが異なる。このデータは有限の完全像であって、無限集合C_{m,p,q}の完全特徴付けではない。

## 検証と追加方法

独立checkerは乗算ループとboolean配列DPで剰余データを再計算し、120全familyを別に列挙して原像数、分類、商、最小高さ、間隔、密度、頻度を比較する。CSVを全行読戻し、巨大整数の文字列とネストをJSONLへ照合する。40探索結果を別算術で完全再生する。

追加データは`write_dataset`の形式でentryをmanifestへ登録し、対応する独立検査と辞書を追加する。任意CSVを同じ名前で差し替えて保証の型を推測させない。大きい将来データは保存先・容量・版・hash・再生成手順を先に定め、無制限にGitへ置かない。
