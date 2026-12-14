# 有限探索の被覆と計算費用

自己検証と独立監査を区別する。数学的主張の根拠は[通常証明](https://github.com/oz-coden/power-sum-equations/blob/main/foundation/papers/theory/phase3-propositions.md)、計算結果は[manifest](https://github.com/oz-coden/power-sum-equations/blob/main/studies/finite-search/data/manifest.json)、実行検証は[検証報告](https://github.com/oz-coden/power-sum-equations/blob/main/studies/finite-search/records/verification-report.md)へ辿れる。

## 成果

5方式の有限完全探索器、独立再列挙器、閉区画被覆、版/hash束縛のatomic checkpoint、停止処理を実装した。all/count/minimumとexists/oneを区別し、未完了から正確な上界や非存在を出力しない。探索条件・費用上限は[仕様](search-algorithms.md)へ明示した。

13データセット、16,921行を生成した。全行をCSV/JSONLで保持し、決定的gzipで圧縮する。manifestは展開後hash、仕様、実装commit、入力hash、実行環境、未測定値、有限/大域の意味を束縛する。データを直接観察する[ローカル画面](https://github.com/oz-coden/power-sum-equations/blob/main/apps/viewer/README.md)は表・フィルタ・軸/系列・4グラフ・原レコード・抽出・表示条件/仮説メモ保存を提供する。

| データ | 行数 |
|---|---:|
| power-residues | 2,015 |
| reachable-residues | 1,890 |
| constant-fibers | 3,618 |
| finite-solvability | 4,920 |
| image-growth | 120 |
| fiber-frequency | 372 |
| constant-classes | 2,520 |
| search-pruning / search-results | 40 / 40 |
| algorithm-performance | 120 |
| forward-inverse | 635 |
| forward-cost | 585 |
| accepted-map | 46 |

有限像・法の像・大域保証を同じものとして扱わない。例：平方差H=2の有限像は{-4,−3,−1,0,1,3,4}で、c=0の原像数は3。H=6では39種類の定数を持つ。法4の排除は再現されるが、有限像は無限のC_{2,1,1}全体ではない。

同次数一致のm2,p=q1,c0はN(H)=H+1となり、素朴なH^(k−m)=H^0だけでは全解数を説明しない。対角族とスケーリングの寄与を区別する。支配条件付き正和T307と単項完全べきは、高次数を一律な逆算困難性と見なせない対照である。[仮説H301–H306](hypotheses-and-observations.md)には説明済み・反証・未確認を分けた。

## 性能の読み方

8 Subject×5方式×3反復、ウォームアップ1回。べき表、suffix条件、部分和、照合、集計、既存局所証明書の生成/独立検査、探索全体、全箱独立再生、serialization、保存、atomic checkpoint writeを分けて測る。checkpoint writeは結果payloadのatomic I/O単体で、途中区画からの再実行時間ではない。再開demoでは別に実際のrunを測る。

tracemallocは探索内のPython割当peakのみ。総費用は記録された非重複phaseの和で、OS全体のRSS・将来の分散通信を含まない。単一共有hostの3反復なので一般的な優劣や漸近的高速性を主張しない。最終データに対応する中央値・範囲は`performance-summary.json`へ自動集計する。

合同枝刈り率が高くても前処理・検査費用で総時間の利益が小さくなる場合がある。ordered出力へ全置換展開する対称性方式は、今回の小箱で直接列挙より遅くなる例があった。重複基数の軌道数や全出力の費用を省略した速度比較を行わない。

## 判定

P0/P1の最小成果は実装・生成・照合の対象。P2の65～99次、外部記憶・並列、高コストの広域比較は保留。順逆計算量の予備値・容易な対照・暗号の定義調査は実施した。通常証明7件は標準原理の特殊化/初等説明であり、数学的新規性は未確定。

[実験の限界](https://github.com/oz-coden/power-sum-equations/blob/main/studies/finite-search/papers/limitations.md)を参照。

## 操作検証

[保存画面](evidence/observatory.png)と[実ブラウザ検査](evidence/browser-report.json)を収録した。Playwright 1.62＋Chromium 136で、選択・抽出・グラフ・巨大整数・hash不一致拒否を確認。実行hostのネットワーク分離のため、同じ静的bytesをrequest routingで供給した。通常の起動はloopback HTTP serverを使用する。
