# Phase 3分析環境のデータ・描画契約

## 集計と座標

明示フィルタ（固定条件・全文検索・厳密c範囲）を適用した全行を集計対象とする。整数の等値・集計キー・ソート・範囲判定は正規十進文字列とBigIntを使う。表示座標と色のみNumber近似へ変換する。

頻度分布はXの厳密値と系列で全抽出行を集計する。Y選択列は使わず、操作を無効化する。Yは集計後の行頻度であり、対数Yもその頻度へ適用する。X欠損（null・未定義・空文字列）は集計対象外として行数を表示する。非数値・Number範囲外のXは厳密キーの頻度を集計するが描画のみ除外する。系列欠損は空文字列の系列で保持する。線形・対数・未使用Y変更は頻度そのものを変えない。

集計後、軸・色の数値性、対数の正値条件を検査し、有効な描画点へ2,500点上限を適用する。抽出行数、集計行数、厳密群数、描画不能理由ごとの点数、有効点数、上限による省略点数を区別する。上限は現在の厳密ソート順に基づく先頭部分であり、全分布の代表標本とは保証しない。CSV/JSONLは全抽出行を保持する。

散布図・折れ線・ヒートマップはX/Yを行ごとに変換する。ヒートマップは色の値の欠損等も理由付きで除外する。同座標の行を暗黙に集約しない。折れ線の接続順は元のXの厳密整数順を使う。頻度棒からの逆引きはその群の代表行であり、棒のtooltipと属性には集計頻度を保持する。

一定軸は中央へ置く。異なる厳密整数のNumber近似が一致する場合も各行・群を保持したまま中央に重なる。一般の軸は絶対最大値で先にスケールし、正負の巨大値の差によるオーバーフローを防ぐ。X/Yと色の正規化を共有する。最終SVG座標の有限性を確認する。描画不能は欠損、非数値・非有限値、Number範囲外、対数非正値を区別し、0で代用しない。近似上の重なりから整数の等値を判断しない。

## 読込みと来歴

対応形式はmanifest `schema_version="3"`、`specification.version="3"`、既存13種類のdataset entryである。新datasetや契約変更時は、検証コードと仕様を明示的に更新する。

1. manifestの版、40桁実装SHA、64桁入力hash、source hash辞書、metadata既定値と継承説明、13entryの一意性・既知IDを検査する。
2. entryのpath=`id.jsonl.gz`、CSV path=`id.csv.gz`、圧縮方式、正の整数行数/bytes/圧縮bytes、SHA-256、重複のないfields、dataset別必須fields、総行数を検査する。entryに明示した実装SHA/input_hashもheaderと一致させる。
3. ソート済みキーの正規JSON `{specification, sources: source_hashes}` のSHA-256とinput_hashを照合する。これは既存Python生成器と同じ入力束縛である。
4. 圧縮bytes、gzip展開、展開bytes、展開後の生bytesのSHA-256、UTF-8、JSONL構文、行数を検査する。
5. 行はobject、一意のrecord_idを持つ。通常行ではIDのdataset prefixと6桁番号、experiment_id、raw_data_idを検査し、実装SHA/input_hashの文字列型とheaderへの一致を要求する。全行のfield unionをentry.fieldsと一致させる。異種taskの個々の行へ、unionの全fieldの存在を要求しない。nullを許容する測定値を0に補完しない。
6. `search-results`だけは完全なsolver recordを保持する既存契約に従い、行のschema_version=3、`search-NNN-algorithm` ID、algorithmの一致を検査し、明示されない実装SHA/input_hashをhash検査済みファイルとmanifestから継承する。明示されている場合は型・一致を検査する。通常行の来歴欠落へこの例外を適用しない。
7. 最新の読込みticketについてのみ、dataset entry、rows、検証済み来歴、revisionを一括確定する。同じ同期区間で表示条件・選択肢・表示来歴を構成する。古い成功・失敗応答は確定済み状態を上書きしない。待機中に編集した全文検索・c範囲は確定時に適用する。

読込み開始・失敗時は旧snapshot・詳細・図・表・raw link・来歴表示を消し、CSV/JSONL/表示条件・メモ保存を停止する。無効なフィルタ中も保存を停止する。保存表示条件と来歴が対応しない場合は復元を拒否する。表示条件・メモはdataset ID、データhash、実装SHA、input_hash、schema/specification版、継承契約を含む検証済みsnapshotから保存する。CSV/JSONLは元レコードを変更せず、search-resultsの来歴は併せて保存する表示条件・manifestで参照する。

これらはファイルと宣言の**内部整合性検査**である。生成者認証、署名検証、全数学的値の再証明ではない。攻撃者がmanifestとデータ全体を矛盾なく書き換えた場合を認証する機能ではない。数学的検算は別の`verification/check_phase3_data.py`等が担う。

## 検証

```sh
node verification/test_analysis.cjs
python -m unittest verification.test_phase3_analysis -v
python verification/browser_phase3_remediation.py --browser-executable /path/to/chromium --output /tmp/phase3-browser
```

通常CIはNode 22と既存Python統合検証を使う。実ブラウザ検証は別途Playwrightを必要とする。検証スクリプトはloopbackサーバを起動して通常接続を試み、不可能なhostでは同じ静的bytesをrequest routingで供給し、実際の経路を報告する。合成fixtureは画面契約の異常入力であり、新しい数学データや生成者の真正性の証拠ではない。
