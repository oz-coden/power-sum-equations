# R3-001 独立監査対応：数学的データ検証契約

> 当時の検査範囲と結果を記録した資料。現在の実行方法は[再現手順](https://github.com/oz-coden/power-sum-equations/blob/main/guides/reproduction.md)を参照。

対象監査：[CONDITIONAL PASS、Medium 3件](https://github.com/oz-coden/power-sum-equations/pull/8#issuecomment-7622051722)。監査済みHEADは`10bbcd933c3727a399db7c33afb7e8b8b237914e`、treeは`262aaf992787ec97edce0bb9ee483102ff11483e`。

この対応はR3-M01～M03の限定修正である。通常証明P01～P06、保存主48,040行、55補助profile、22 CSV/JSONL gzip、仮説・反例、生成来歴、旧証拠を保持する。独立差分再監査の合格やmainマージを宣言するものではない。

## M01：到達集合と最小飽和閾値

R3契約は法と次数から全剰余代表のべき像を構成し、120 familyの全66符号分割を正確な集合として計算する。次数0の0^0=1、空和{0}、正項と負項の対応を含む。像数、厳密密度、近似値、正和からの増加、符号対称性も検査する。

正次数では正和を全剰余になるまで拡大し、最初の項数を保存閾値へ照合する。全体に達する直前の非飽和と、零追加による包含が最小性を支える。次数0は非飽和とし、best/all-splitsの窓内閾値、上界M−1、素数冪成分の最大値も確認する。保存対象の法は素数または素数冪であり、CRTの一般命題を新しく実験で証明したとは扱わない。

元の空和`[0]→[1]`と閾値`1→2`に加え、同件数異集合、符号誤用、密度不整合、非最小/過小閾値、次数0の誤飽和を拒否する。

## M02：Subjectと正確profile

55補助profileは次数・法をIDから読み、固定対象集合と一致させる。全基数のmodular powで正確像と各fiberを再計算し、順序・重複・対象剰余・原像数・入力総数を比較する。主recordの像数、零fiber、最小/最大、非空fiber histogram、単元/非単元、密度等も照合する。

`R3P-1001-1→R3I-1001-2`の誤参照は、法・生成来歴が一致していても拒否する。profileのない条件はnullのまま保持し、別条件で補わない。全体検証で確定したprofileを凍結して利用し、選択後にはprofileを再取得しない。遅れた応答によるprofileの付け替え経路を除去した。

## M03：正式実験の全被覆

固定planを契約内の期待値と比較し、正式modeの8べきshard、signed、saturationの10主dataset、48,040 Subject、55補助profileを要求する。各shardの法・次数、120 family×66分割、飽和120 Subject、各ID、field/型/nullability、単元群型によるblockを照合する。行数を保った重複・欠落、仕様外Subject、未実施法の実施済み宣言も拒否する。

校正pilotは別の有効modeとして識別できるが、正式入口では48,040行を持つ実験として表示しない。初期表示の前に全10 JSONLと補助辞書を読み、hashと意味・被覆を確認する。未読込みのdatasetを完全と称するlazyな確定は行わない。保存観察は実際に完了した`experiment_validation`を含む。

## 状態管理・検証範囲

共通`analysis/app.js`はbyte不変。R3 bootstrapが共通renderer全体のdigestと各適用箇所を確認し、データroot、表示前barrier、検証済みprofile参照をR3専用に適用する。ロード失敗時はsnapshot、表、描画、詳細、rawリンク、全保存を消去・停止する。disabledボタンのイベント関数を直接呼んでも不正snapshotを利用しない。正常再読込みで復旧し、遅れた旧dataset応答はrevision検査で破棄する。

ブラウザが全基数を再列挙するのは120符号/飽和familyと55profileである。他の39,945べき条件にはSubject被覆、field/型、原像総数、密度、群型、block、周期等の構造検査を適用し、保存独立算術とCLI checkerを併用する。hash検査を数学的意味検証や生成者認証の代用にしない。保存元CSVの全件対応はCLI checker、画面exportは検証済みJSONLからの出力が担う。

## 来歴・数学評価

| 役割 | SHA |
|---|---|
| 旧正式生成source | `a7fde6b26f062eee208cb0e0a148f018060fe48e` |
| 旧保存実行source | `307f27afacdfb5000366be57564e8b0e3bb688f5` |
| 修正実装source | `3ba2fdff5e86ce14ee8b8b82f1a957ad0dc9d1ae` |
| 今回の保存検証実行source | `8c91cfc8eeca49be1123aff28df26f092d4c7e05` |
| 保存検証実行tree | `c2e171c18ded2e96227a9607369abf0cf3cb1891` |
| 証拠追加後の最終HEAD/tree・最終CI | PR #8へ外部記録し、自己参照を避ける |

旧24 source・8 artifactのhashは旧実行commitへの束縛として全て検証し続ける。変更した4 sourceだけを`validator-amendment.json`で実commitと元/改訂hashへ別束縛した。旧archive、旧guard、R4-L01のreceiptは保持する。改訂receiptのhash改変・commit取り違え・source欠落を拒否することも確認した。

局所結果索引にはP01～P06の独立AI通常証明評価を関連付けた。有限補助検査・独立算術・文献新規性・優先権・人間専門家査読・一般形式証明は別の状態として扱う。大域56命題/121主張台帳へ無条件に統合していない。取得可能な履歴の内容/親順序と、未観察性の外部時刻証明を区別し、過去の証明を事後作成しない。

## 再現と提出範囲

```sh
python verification/import_r3_001_history.py
python -m unittest verification.test_r3_response -v
node verification/test_r3_response.cjs
python -m verification.r3_response_preservation
python verification/browser_r3_response.py --browser-executable /path/to/pinned-chrome --output /tmp/r3-response
python verification/run_r3_001.py --cff-schema /path/to/official-cff-1.2.0-schema --output /tmp/r3-report.json
```

既存47工程を保持し、新Python、JS、差分保全の3工程を追加する。統合50工程、Python162件、JavaScript151群、Lean24補助命題、Z3 3モデルを対象とする。実ブラウザでは42意味変異をJSONL/CSV/hash/view再束縛付きで検査し、元6受理probe、異常時の消去、直接保存呼出し、復旧、応答順序逆転を含む。正常8表示は1,515抽出/1,503描画、欠損12保持、上限省略0を維持する。

## 保存検証の実測と証拠

上記保存sourceで統合50工程、Python162件、JavaScript151群、Lean24補助命題、Z3 3モデルがPASS。42意味変異をPython・JS・実HTTPブラウザで拒否し、正常8表示と旧回帰も維持した。新17source・12artifactの束縛は`verification/evidence/r3-001-response/manifest.json`で検証できる。旧24source・8artifactの記録は保持されている。

同じpinned Chromiumによる各8表示の単発比較では、修正前の初回表示中央値0.189秒/最大0.354秒から、修正後は中央値1.503秒/最大1.549秒となった。ページJS heap最大は27,641,605から86,131,021 bytesへ増えた。これは全主Subjectと補助profileを表示前に検証する費用であり、OS RSS・仮想メモリや一般性能優位の計測ではない。同一ページ内では検証済みfamily/profileと全体検証結果を再利用する。検証範囲を曖昧にするための遅延確定は行わない。
