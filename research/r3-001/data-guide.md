# R3-001のデータ定義と観察手順

新規データは有限環Z/MZ上の写像と加法像であり、整数方程式の大域可解性を表す表ではない。正次数の基数は0,…,M−1を全て使用し、次数0は0^0=1として別扱いする。

## ファイルと型

fresh cloneでCLI検証する前に `python verification/import_r3_001_history.py` を実行する。保存されたGit commit/treeのSHAを維持したまま復元し、数学データの生成SHAを再ラベルしない。Web画面は通常のHTTP配信だけで動作する。

`datasets/r3-001/manifest.json`が全10主datasetを列挙する。`power-wide-00`～`07`は法を50個ずつ、全100次数を保持し各5000行。`signed-wide`は7920行の全到達集合、`saturation-wide`は120行の閾値である。`image-pool`の55行は選択条件の全image/fiberであり、主条件数には重複計上しない。

JSONL.gzとCSV.gzは同一データの別形式。manifestのsha256/bytesは解凍後JSONL、compressed_bytesはgzip本体、csv_sha256は解凍後CSVを拘束する。manifestのinput_hashはcanonical JSONのspecificationとsource_hashesから計算する。各行のimplementation_sha/input_hashがmanifestと一致する。

次数・法・項数は小さなJSON整数。像数・fiber数・密度の分子分母は正確な十進文字列。density_approx、zero_share_approx、max_fiber_share_approxだけは表示用近似である。nullは0ではない。保存CSVでは配列・bool・nullをJSON表記で格納する。既存ObservatoryからのCSV exportではnullは空欄になるので、型付きの再解析にはJSONLまたは辞書を併用する。

power行のfiber_histogramは`[原像数, その原像数を持つ出力剰余の個数]`の配列。頻度の和は像数、原像数×頻度の和はM。unit_image_count/nonunit_image_countは出力像の内訳、unit_input_count/nonunit_input_countは入力基数の内訳であり、混同しない。zero_fiberは出力0へ写る入力数で、最大とは限らない。

eventual_startはA=max素因数指数、function_periodはCarmichael λ(M)。P01の通常証明が最小性を与える。短い観察窓だけから推定した周期ではない。minimum_eventual_image_countは2^ω(M)、period_minimum_attainedはm≥Aという適用条件も含む。

signed行はp正項・q負項、k=p+qの像Sの全昇順residuesを保存する。residue_countはその長さ、gain_over_pureは同じm,M,kの正和(k,0)からの個数差である。同じ長さでも集合が違う場合がある。正負交換を自動的に同一視しない。

saturation行のminimum_positive_termsは正和が全剰余に達する正確な最小k。次数0はnull。best/all_splits_threshold_in_windowはk≤10での最初の到達で、nullはその窓で未到達という意味。正次数の閾値が無限という意味ではない。正和閾値は必要ならM−1まで計算して確定する。

## 表示・選択・export

`analysis/r3-001-tours.html`の8条件は数学的な問いごとにdataset・全行フィルタ・軸・選択record・来歴を固定している。本文検索はJSON全fieldを対象とする。全行を集計する表、描画可能な点、点数上限による省略、欠損による除外は別である。初期画面で先頭から描かれた点を全体分布の代表標本と呼ばない。

1. 断面を開き、抽出行数と描画noticeを確認する。
2. 点または行を選び、record ID、正確な整数値、residues/fiberを読む。
3. rawリンクからmanifestでhash固定された元gzipへ戻る。
4. CSV/JSONLはページ中の行だけでなく抽出全行をexportする。
5. 観察・仮説メモを書いて保存する。提案メモは証明へ自動昇格しない。

8条件のexport行数合計1515は、重なる断面を含む選択行数の和であり、1515個の独立観測ではない。saturationは120抽出・108描画・12欠損・点数上限省略0で、欠損行も表とexportに残る。全8条件とも点数上限省略0を実ブラウザで確認する。

## 次の観察

P05/P06に含まれない次数・素数冪の混合符号増加量をO01として残す。P03は合成法を成分へ還元するが、成分そのものの最適閾値はO02である。既存の観察条件を変更した場合、発見・保留の区別と、新しく見た範囲をメモに残す。局所到達を大域存在の証明とはしない。

## 独立監査後の検証契約

R3入口は正式planから10主datasetの期待Subjectを構成し、全JSONLと55補助profileを読み終えてからsnapshotを公開する。初期読込み中・失敗時には表・描画・詳細・rawリンク・export・観察保存を確定状態として公開しない。保存観察のexperiment_validationは、実際に全体の被覆を確認した範囲を記録する。校正pilotは有効な別modeだが、この正式実験入口で完全な48,040行として表示しない。

120の符号・飽和familyは、全剰余代表0…M−1のmodular pow、集合畳込み、飽和直前までの正和により再計算する。次数0では0^0=1、空和は{0}である。55profileも全像・全fiberを直接再計算し、次数・法・ID・来歴・主recordの要約へ照合する。検証後のprofileは固定したメモリ内の値を利用し、選択後の別HTTP応答で付け替えない。

残る39,945べき条件は、Subject被覆・型・原像総数・密度・群型・block・周期メタデータ等の構造検査を行う。ブラウザで全基数を再列挙するものではなく、保存された独立算術とCLI checkerの検査を併用する。hashは転送整合性を検査し、意味検査や生成者の認証とは区別する。CSV exportは検証したJSONLから構成し、保存元CSV自体の全件照合はCLI checkerが担う。

共通rendererはbyte不変。R3 bootstrapはその全体digestを確認し、R3専用の表示前検証と検証済みprofile参照だけを適用する。過去の生成SHA・保存実行SHAと現在のvalidator sourceは別のreceiptで束縛する。独立監査のP01～P06通常証明PASSは局所索引へ記録するが、新規性・優先権・人間査読・一般形式証明を意味しない。取得可能なローカル履歴は内容と親順序の証拠であり、外部の未観察時刻証明ではない。次回の事前固定は生成前の時刻付き公開commit等で残す。
