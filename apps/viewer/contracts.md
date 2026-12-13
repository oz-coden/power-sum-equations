# Phase 3分析環境のデータ・描画契約

## 集計と座標

明示フィルタ（固定条件・全文検索・厳密c範囲）を適用した全行を集計対象とする。整数の等値・集計キー・範囲判定は正規十進文字列とBigIntを使う。ソートの数値比較は下記の十進契約に従い、表示座標と色のみNumber近似へ変換する。

## 数値比較と表現の責務

| 責務 | 関数・契約 |
|---|---|
| 厳密整数判定 | `integer`。正規十進整数文字列またはsafe integer Number。c範囲と従来の頻度キーに使う |
| 十進数の解釈 | `decimal`。符号、十進係数の桁列、BigInt指数へ分解。小数・指数表記・巨大整数・混合を同じ値モデルで扱う |
| 数値比較 | `compareNumeric`。正規整数同士はBigInt、それ以外は符号・十進桁位置・係数を正確に比較。欠損・カテゴリ・非有限Numberは受け付けない |
| カテゴリ比較 | `compareCategory`。表示文字列の自然順。自然順の同順位は文字列順で決める。数値順として使用しない |
| 表・選択肢の混合比較 | `compare`。昇順では数値、カテゴリ、欠損の固定区分。同じ数値区分内は十進比較。降順は全体を反転。型区分を二者ごとに切り替えて推移性を崩さない |
| 描画変換と分類 | `coordinate` / `numeric`。比較とは別にNumberへ変換し、欠損、非数値/非有限、overflow、非零値のunderflow、真の0、負、正を区別 |
| 頻度集計キー | 正規整数は従来通りBigIntの十進文字列。それ以外は元の文字列表現。数値比較が同値でも、`1` / `1.0` / `1e0`を新たに統合しない |

受け付ける数値は有限Number、または十進文字列である。文字列は前後の空白を除き、任意の符号、整数/小数（`0.2`、`.2`、`1.`等）、任意の十進指数を許す。16進表記、Infinity、NaN、boolean、object等は数値ではない。指数に比例する長さの0列や10のべきを生成せず、巨大な指数も比較用BigIntとして扱う。任意精度の四則演算・実数描画ライブラリではない。

**NumberはJavaScriptの`String(value)`による最短往復十進表現を比較値と定義する。** 例えばNumberの`0.2`と文字列`"0.20"`、`"2e-1"`は同値とする。IEEE 754の内部値を厳密二進有理数として比較する契約ではない。既にNumberへ丸められたunsafe整数や、0へunderflowしたNumberから元の入力値は復元できない。厳密整数の原データは引き続き十進文字列で保持する。文字列の2^53と2^53+1、またはその間の小数はNumberへ変換せず整列できる。0と負の0は数値比較上同値。

比較は反対称性・推移性・同値類との整合を要求する。描画範囲外の`1e400`や`1e-400`も、十進比較は可能である。分類・描画できるかどうかを数値の大小関係へ混入させない。

頻度分布はXの厳密値と系列で全抽出行を集計する。Y選択列は使わず、操作を無効化する。Yは集計後の行頻度であり、対数Yもその頻度へ適用する。X欠損（null・未定義・空文字列）は集計対象外として行数を表示する。非数値・Number範囲外のXは厳密キーの頻度を集計するが描画のみ除外する。系列欠損は空文字列の系列で保持する。線形・対数・未使用Y変更は頻度そのものを変えない。

集計後、軸・色の数値性、対数の正値条件を検査し、有効な描画点へ2,500点上限を適用する。抽出行数、集計行数、厳密群数、描画不能理由ごとの点数、有効点数、上限による省略点数を区別する。上限は現在の厳密ソート順に基づく先頭部分であり、全分布の代表標本とは保証しない。CSV/JSONLは全抽出行を保持する。

散布図・折れ線・ヒートマップはX/Yを行ごとに変換する。ヒートマップは色の値の欠損等も理由付きで除外する。同座標の行を暗黙に集約しない。折れ線の接続順は元のXに`compareNumeric`を適用し、厳密整数順と非整数の数値順を両立する。カテゴリ比較を使用しない。頻度棒からの逆引きはその群の代表行であり、棒のtooltipと属性には集計頻度を保持する。

一定軸は中央へ置く。異なる厳密整数のNumber近似が一致する場合も各行・群を保持したまま中央に重なる。一般の軸は絶対最大値で先にスケールし、正負の巨大値の差によるオーバーフローを防ぐ。X/Yと色の正規化を共有する。最終SVG座標の有限性を確認する。描画不能は欠損、非数値・非有限値、Number範囲外（overflow/underflow）、対数ゼロ、対数負値を区別し、0で代用しない。非零十進文字列がNumberで0となる場合は線形・対数双方でunderflowとして除外する。`5e-324`等、Numberで正に表現できるsubnormalは保持する。原レコード・頻度・表・exportは除外によって変更しない。近似上の重なりから整数の等値を判断しない。

## 読込みと来歴

対応形式はmanifest `schema_version="3"`、`specification.version="3"`、既存13種類のdataset entryである。新datasetや契約変更時は、検証コードと仕様を明示的に更新する。

1. manifestの版、40桁実装SHA、64桁入力hash、source hash辞書、metadata既定値と継承説明、13entryの一意性・既知IDを検査する。
2. entryのpath=`id.jsonl.gz`、CSV path=`id.csv.gz`、圧縮方式、正の整数行数/bytes/圧縮bytes、SHA-256、重複のないfields、dataset別必須fields、総行数を検査する。entryに明示した実装SHA/input_hashもheaderと一致させる。
3. ソート済みキーの正規JSON `{specification, sources: source_hashes}` のSHA-256とinput_hashを照合する。これは既存Python生成器と同じ入力束縛である。
4. 圧縮bytes、gzip展開、展開bytes、展開後の生bytesのSHA-256、UTF-8、JSONL構文、行数を検査する。
5. 行はobject、一意のrecord_idを持つ。通常行ではIDのdataset prefixと6桁番号、experiment_id、raw_data_idを検査し、実装SHA/input_hashの文字列型とheaderへの一致を要求する。全行のfield unionをentry.fieldsと一致させる。異種taskの個々の行へ、unionの全fieldの存在を要求しない。nullを許容する測定値を0に補完しない。
6. `search-results`だけは完全なsolver recordを保持する既存契約に従い、行のschema_version=3、`search-NNN-algorithm` ID、algorithmの一致を検査し、明示されない実装SHA/input_hashをhash検査済みファイルとmanifestから継承する。明示されている場合は型・一致を検査する。通常行の来歴欠落へこの例外を適用しない。
7. 最新の読込みticketについてのみ、dataset entry、rows、検証済み来歴、revisionを一括確定する。同じ同期区間で表示条件・選択肢・表示来歴を構成する。古い成功・失敗応答は確定済み状態を上書きしない。待機中に編集した全文検索・c範囲は確定時に適用する。

## 表示条件の検証と復元

URL hashはJSONのview objectとする。空のhashは通常の既定表示。空でない不正JSON、未対応版、未知の設定は拒否し、表示・保存を停止する。`version="3"`と既知の`dataset`は必須。その他の省略項目は検証済みdatasetの既定設定へ復元する。過去に出力した完全なversion 3 viewも受け付ける。

| 項目 | 受入条件 |
|---|---|
| chart / scale | scatter/line/heatmap/histogram、linear/logのみ |
| x/y/z | 対象datasetの十進数値field。現在無効なY/色操作の設定もfieldとして検査 |
| series / sort | 系列は全系列の空文字または既知field、ソートは既知field |
| filters | UIで提供するfieldと、そのdatasetに存在する文字列valueのみ。空文字は全値 |
| query / cmin/cmax | 検索は文字列。c範囲は空または正規十進整数文字列で、下限≤上限 |
| descending | booleanのみ。内部状態、実際の順序、ボタン表示、保存値を同時更新 |
| selected_record_id | null/省略または抽出集合に属するrecord ID。未知・フィルタ外のIDを持つURLは拒否 |
| provenance | 明示時はdataset/hash/SHA/input_hashを必須とし、明示した版・行数・継承契約等も検証済み来歴と一致。未知fieldも拒否 |

来歴を含まない旧version 3 viewは、今回検証したデータへ適用したことを画面で明示する。元の観察時点のデータを認証したとは扱わない。復元後の保存には今回の検証済み来歴を含める。`selected_record_id`の省略は従来通り先頭行を選択し、明示nullは未選択を維持する。

URL条件は検証後に一括適用し、DOMへ任意のキーをそのまま書き込まない。通常操作でも同じview契約を検査する。フィルタ変更により選択行が外れた場合は選択を解除する。無効な表示条件では図・表・選択詳細を消し、条件修正まで保存を停止する。昇降順は通常操作・URL復元・dataset切替のいずれでも同じ同期処理を使う。

読込み開始・失敗時は旧snapshot・詳細・図・表・raw link・来歴表示を消し、CSV/JSONL/表示条件・メモ保存を停止する。無効なフィルタ中も保存を停止する。保存表示条件と来歴が対応しない場合は復元を拒否する。表示条件・メモはdataset ID、データhash、実装SHA、input_hash、schema/specification版、継承契約を含む検証済みsnapshotから保存する。CSV/JSONLは元レコードを変更せず、search-resultsの来歴は併せて保存する表示条件・manifestで参照する。

これらはファイルと宣言の**内部整合性検査**である。生成者認証、署名検証、全数学的値の再証明ではない。攻撃者がmanifestとデータ全体を矛盾なく書き換えた場合を認証する機能ではない。数学的検算は別の`verification/check_phase3_data.py`等が担う。

## 検証

```sh
node verification/test_analysis.cjs
python -m unittest verification.test_phase3_analysis verification.test_analysis_numeric -v
python verification/browser_phase3_remediation.py --browser-executable /path/to/chromium --output /tmp/phase3-browser
python verification/browser_phase3_numeric.py --browser /path/to/chrome-headless-shell --output /tmp/phase3-numeric-browser
```

通常CIはNode 22と既存Python統合検証を使う。十進比較の197値の全比較行列、固定seedの20,000三つ組、実データの数値列をPython Decimalの別参照と比較する。Numberの解釈にはJavaScript組込みStringだけを使い、対象の比較関数を期待順の生成へ使わない。実ブラウザ検証は別途Playwrightを必要とする。従来のremediation検証はHTTP不可能時にrequest routingを許す。numeric検証は実loopback HTTPだけを使い、整数/非整数X、4グラフ、2尺度、系列、table、復元と異常入力を検査する。全軸の直積や他ブラウザを保証するものではない。合成fixtureは画面契約の試験用であり、新しい数学データや生成者の真正性の証拠ではない。
