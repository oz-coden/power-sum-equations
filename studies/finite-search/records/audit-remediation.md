# Phase 3監査対応・分析環境の健全性修正

> 当時の検査範囲と結果を記録した資料。現在の実行方法は[再現手順](https://github.com/oz-coden/power-sum-equations/blob/main/guides/reproduction.md)を参照。

本報告は実装担当者による修正と自己検証であり、独立監査ではない。[独立監査](https://github.com/oz-coden/power-sum-equations/pull/4#issuecomment-7548672601)のMedium 3件・Low 1件を対象とする。P0の監査済み契約は維持し、P1の欠陥を修正した。mainマージ・Phase 4正式移行の判断には独立差分再監査を要する。大規模探索は別ゲートである。

## 対象と提出物

| 項目 | 対象 |
|---|---|
| 修正前 | `abe4f131089f1a8f63a605ccf05a390d98e4d544` |
| Phase 2確定 | `22b752d377c88d158a4f67c0535f92e3f770f4de` |
| 修正実装コミット | `e45ca3df714fcece3fccb4d21d0a795940a7ad49` |
| 実装tree | `cf913c452c8570d205dbfc2b68b13deaf148225d` |
| 更新先 | 既存PR #4 / `research/phase-3` |
| 提出範囲 | 実装修正14ファイル＋本報告・再現証拠。後続の証拠収録コミットで実装bytesを変更しない |
| 最終HEAD・CI | PR #4の日本語対応報告で、証拠収録後のSHAとpush/PRのCIを固定する |

[描画・データ契約](https://github.com/oz-coden/power-sum-equations/blob/main/apps/viewer/contracts.md)、[ブラウザ結果](https://github.com/oz-coden/power-sum-equations/blob/main/studies/finite-search/papers/evidence/remediation/browser/browser-report.json)、[集計・座標・来歴10群](https://github.com/oz-coden/power-sum-equations/blob/main/studies/finite-search/papers/evidence/remediation/analysis-contracts.json)、[保全hash](https://github.com/oz-coden/power-sum-equations/blob/main/studies/finite-search/papers/evidence/remediation/protected-assets.json)、[19工程の統合結果](https://github.com/oz-coden/power-sum-equations/blob/main/studies/finite-search/papers/evidence/remediation/integrated-report.json)を収録する。入力hash一覧により、記載HEADだけでなく実際に検査したbytesへ束縛する。

## 個別対応

| ID | 根本原因 | 修正前の再現 | 修正後・検証 |
|---|---|---|---|
| M01 | 未使用Yの欠損・数値性・対数条件を、頻度集計前の行抽出に使っていた | 指定39行でY=count→cに変えると3本の棒が2本へ減り、誤った頻度17/2となる | 頻度専用経路で全抽出行を厳密X/系列別集計。Y選択を無効化。線形/対数、未使用Y=count/c/minimum_heightで34/4/1を維持 |
| M02 | 巨大な一定値へ1を加えてもNumber値が変わらず、正規化の分母が0 | 7^64の単一点でcircleのcx=NaN、cy=330 | 一定・近似衝突軸は中央。監査例はcx=505、cy=190。差を取る前に絶対最大値でスケールして巨大な正負範囲にも対応 |
| M03 | hash/行数のみを確認し、行の来歴とmanifest、確定状態・保存元を束縛していなかった | 元データbytes/hash/行数のままheaderをf×40/a×64へ変更しても読込み・メモ保存が成功し、行の来歴と矛盾 | schema/specification版、entry ID/path/fields/bytes/hash/行数、入力束縛、行識別・実装SHA/input_hashを検査。最新ticketの検証済みsnapshotのみを一括確定・保存 |
| L01 | 一律困難性と費用単調性を同じ主張として棄却 | T307の容易な高次数族から、同一族・同一費用モデルでの単調増加まで反証した扱い | H304の棄却対象を高次数だけによる一律困難性の保証へ限定。旧description/formal/quantifiersを履歴に保持。費用単調性は`undetermined` |

M01ではX欠損を行数として区別し、描画不能なXの頻度も厳密キーで集計してから描画だけを除外する。7,000行・3,000群のfixtureで全頻度を参照Counterと照合し、2,500点上限を集計後へ適用した。集計総数7,000と描画点数2,500を混同しない。未使用Y=null/0/負数/非数値も、集計へ影響しない。

M02ではX/Y双方の巨大な一定値、全点一致、通常の0・負値、正負をまたぐ10^308、Number範囲外、非数値、欠損、対数非正値を区別する。散布図・折れ線・ヒートマップ・頻度分布の全SVG座標を有限値として検査した。2^53と2^53+1は近似座標が一致しても別レコード・別頻度群として保持し、BigIntソート・範囲フィルタ、表・詳細・CSV/JSONLで厳密文字列を維持する。

M03では各行に全dataset field unionを要求しない。異種taskの許された欠損とnullを維持する。通常の12datasetは明示された実装SHA/input_hashの型・headerとの一致を必須とする。`search-results`のみ完全solver recordの既存形式に従い、schema/ID/algorithm・file hashを検査し、欠落する来歴をmanifestから継承する。明示値があれば例外なく一致を検査する。読込み中・失敗時は図、表、詳細、来歴、旧snapshotを消して保存を停止する。古い成功・失敗応答を無視し、待機中の検索条件変更を最新datasetへ適用する。

これは来歴の内部整合性検査であり、生成者認証・署名・全数学的値の再証明ではない。manifestとデータ全体の矛盾しない改変を認証する機能ではない。

## 横断確認で追加修正した問題

- ヒートマップの色の`max-min`も、巨大な正負値でオーバーフローし得た。座標と同じ有限正規化を適用し、色の欠損・描画不能理由を通知する。
- 折れ線を近似X差で並べていた。元の厳密整数X順で接続する。
- 線形頻度棒が最小頻度を基準にしていた。ゼロ基準とし、34/4/1の棒の高さが頻度へ比例することをブラウザで検査する。
- 表示条件やメモが、読込み中・失敗後の古いentry/来歴や、無効なフィルタ状態を保存できた。検証済みsnapshotと有効な表示条件を保存の前提にした。
- フィルタで選択行が外れても古い詳細が残っていた。抽出集合から外れた選択を解除し、保存する選択IDの不整合を防ぐ。

## 実ブラウザと再現証拠

Google公式配布のChrome for Testing **136.0.7103.25**をPlaywrightから起動した。実行ファイルのSHA-256はブラウザ報告に記録する。テストと同じプロセス内で起動したloopback HTTPサーバへ**通常接続が成功**し、正常な13datasetの操作は実HTTPで確認した。別execで起動したサーバへの接続はこのhostで分離されるが、同一プロセス内サーバで解消できた。異常入力・遅延応答・修正前ソースは、loopback origin上のrequest routingで既存静的bytesまたは明示したfixtureを供給して検査した。

| 検査 | 結果 |
|---|---|
| 13dataset × 4グラフ × 線形/対数 | 104組合せ。独立した参照集計と描画点数を照合、座標・polyline・色・軸ラベルにNaN/Infinityなし |
| 全13datasetのCSV/JSONL | 全行・全fieldの意味上の一致。整数の十進文字列は完全一致。host時間のJSON表記差は数値として照合 |
| 生レコード逆引き・メモ保存 | 各datasetの実レコード・raw link・検証済み来歴・データhashを照合 |
| M01反例 | 指定39行、X=count、全系列、Y選択3種類、線形/対数で34/4/1 |
| 描画上限 | 7,000行→3,000厳密群、全行から集計後2,500点。表示値を独立Counterと照合 |
| M02反例 | 7^64の1点を有限な中央座標で描画。詳細・CSV/JSONLで元の厳密値を確認 |
| 合成座標 | 正/負の巨大な一定値、0、全点同一、近似整数衝突、±10^308、欠損・範囲外等の7ケース×8表示 |
| M03異常入力 | 24fixtureを拒否。header SHA/hash、schema/spec版、entry混在、fields、行数、hash、行来歴欠落/型/不一致、重複ID、非object、不正JSONL、破損gzip等 |
| 継承例外 | 正常search-resultsを利用可能。明示来歴不一致・型の異常はJS検証群で拒否 |
| 非同期 | 高速切替後の旧成功・旧失敗を無視。待機中の保存停止、検索編集の保持、確定datasetとメモ来歴の一致 |
| 表示条件復元 | URLから再読込みし、監査例の1点と保存来歴を再現 |

修正前の3反例も、旧HEADのgit blobから今回新たに再実行した。過去の成功報告を今回の検証の代用としていない。

- M01：[修正前](https://github.com/oz-coden/power-sum-equations/blob/main/studies/finite-search/papers/evidence/remediation/browser/before-M01.png) / [修正後](https://github.com/oz-coden/power-sum-equations/blob/main/studies/finite-search/papers/evidence/remediation/browser/after-M01.png)
- M02：[修正前](https://github.com/oz-coden/power-sum-equations/blob/main/studies/finite-search/papers/evidence/remediation/browser/before-M02.png) / [修正後](https://github.com/oz-coden/power-sum-equations/blob/main/studies/finite-search/papers/evidence/remediation/browser/after-M02.png)
- M03：[修正前](https://github.com/oz-coden/power-sum-equations/blob/main/studies/finite-search/papers/evidence/remediation/browser/before-M03.png) / [修正後の拒否](https://github.com/oz-coden/power-sum-equations/blob/main/studies/finite-search/papers/evidence/remediation/browser/after-M03-rejected.png)
- [全行集計と描画上限](https://github.com/oz-coden/power-sum-equations/blob/main/studies/finite-search/papers/evidence/remediation/browser/all-row-frequency-cap.png)
- [厳密JSONL](https://github.com/oz-coden/power-sum-equations/blob/main/studies/finite-search/papers/evidence/remediation/browser/huge-exact.jsonl) / [CSV](https://github.com/oz-coden/power-sum-equations/blob/main/studies/finite-search/papers/evidence/remediation/browser/huge-exact.csv) / [保存来歴](https://github.com/oz-coden/power-sum-equations/blob/main/studies/finite-search/papers/evidence/remediation/browser/verified-observation.json)

合成fixtureは画面契約の試験用であり、新しい数学的成果ではない。元の数学データを変更・再生成していない。

## 数学的成果の保全と回帰

修正開始前に追跡263ファイルをhash化した。`powersum/`、`formal/`、`datasets/`、`research/theory/`、`research/references/`、`experiments/`の**123ファイル**について修正前後のbyte/SHA-256一致を確認した。13datasetのCSV/gzip/JSONLとmanifest、11生成入力、T301～T307の本文・依存、5探索方式・区画・中断再開・停止、Phase 0～2の受入資産を保持する。文献53件・主張102件・依存DAG152ノードに変更はない。

H304は仮説metadataの訂正であり、データ生成の11入力に含まれない。生成実装SHA/input_hash、保存実時間、T307の数学的値を変更しない。実測時間、アルゴリズムの上界、問題固有の下界、暗号学的困難性を区別する。単調性に有効な反例を得たとは扱わない。

既存19統合工程を実行し、27既知レコード、48完全箱、従来67テスト＋追加1 unittest（内部10 JS群）、Lean 19補助命題、Z3 3モデル、16,921行と40探索結果のreplayを検査した。CIへNode 22を追加し、JS検証を既存unittest工程に組み入れた。過去の独立監査13,645方式実行は全面再現せず、変更のない探索器に対する既存回帰と影響範囲の追加検査を用いる。

## Phase 4への引継ぎと限界

[ロードマップ](https://github.com/oz-coden/power-sum-equations/blob/main/studies/finite-search/papers/limitations.md)へ、独立監査第16節の剰余像拡大、素数法/素数冪/合成法、gcd・単元/非単元・valuation・CRT、原像数/最小高さ/可解境界、既知説明からの残差、H306の枝刈り率と総費用、発見/検証データの分離を優先事項として記録した。将来のデータ分割・照会・正確集計・密度表示と外れ値保持も別設計として記録した。

剰余実験の次数拡張と一般探索器の次数上限拡張は別契約である。数GB級の照会製品、外部記憶・並列探索、P2保留機能の実装には着手していない。一般探索は既存のm≤64等の有限契約を維持する。

未確認なのは他ブラウザ・OSでの動作、大規模時のメモリ/描画性能、生成者認証、未判定領域の新規性・困難性等である。今回のPASSを数学全体の形式証明・暗号安全性・大規模探索の開始許可へ拡張しない。

**提出判定：独立差分再監査へ提出可能。** 最終HEADのpush/PR CI結果と対象固定をPR対応報告に添付し、READYを確定する。mainマージとPhase 4正式移行は再監査後の判断とする。
