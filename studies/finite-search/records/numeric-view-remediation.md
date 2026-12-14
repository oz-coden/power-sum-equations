# Phase 3残存指摘の対応：数値順・描画範囲・表示条件

> 当時の検査範囲と結果を記録した資料。現在の実行方法は[再現手順](https://github.com/oz-coden/power-sum-equations/blob/main/guides/reproduction.md)を参照。

本報告は実装担当者による修正と自己検証であり、独立監査ではない。[独立差分再監査](https://github.com/oz-coden/power-sum-equations/pull/4#issuecomment-7557614123)のN-M01と非阻害N-L01～N-L03を対象とする。前回監査対象は`90b65e53f229725921e8f3c709c36cad0e6c7533`。修正実装SHA、最終HEAD/tree、最終CIはPR #4の対応報告で固定する。

## 根本原因と責務の分離

以前の折れ線は、元のXに共通compareを適用した。両辺が正規整数でなければ文字列自然順へ進むため、0.2が0.11より前になった。数値とカテゴリを二者ごとに同じfallbackへ流す設計を改めた。

- `compareNumeric`は厳密整数のBigInt順と、十進係数・指数による小数/指数/混合の順を両立する。描画用Numberへ一律変換しない。
- `compareCategory`はカテゴリの表示文字列だけに使用する。表の`compare`は数値→カテゴリ→欠損という固定区分で推移性を保つ。
- `coordinate`は比較から分離し、Numberのoverflow/underflowと、真の0/負/正/欠損/非数値を分類する。
- 頻度キーは従来通り保持し、比較上同じ値の別表記を新たに統合しない。
- `validateView`は条件と来歴・選択行を検査してから復元し、通常操作にも同じ契約を適用する。

詳細は[比較・描画・復元契約](https://github.com/oz-coden/power-sum-equations/blob/main/apps/viewer/contracts.md)。Numberの比較値は組込みStringの最短往復十進表現と定義する。既に丸められたNumberから元の整数・十進入力を復元するものではない。

## 個別対応

| ID | 対応 |
|---|---|
| N-M01 | 折れ線をcompareNumericで接続。表ソートも同じ十進値モデルで整列。巨大整数と小数の混合を正確に比較 |
| N-L01 | 非零文字列のNumber変換結果が0ならunderflowとして線形/対数双方で除外。原データを0へ変更しない。subnormalは保持 |
| N-L02 | version/dataset、chart/scale、軸・色・系列・ソート、filterのfield/value、c範囲、boolean降順、抽出内の選択ID、来歴を検査。未対応版・不正JSONを黙って採用しない |
| N-L03 | 内部descending、ボタン表示、実際のソート、保存値を共通処理で同期。通常操作・復元・dataset切替を検査 |

選択IDを新たにviewへ含め、クリックした行を復元できるようにした。フィルタで除外した選択は解除する。来歴なしの旧version 3条件は現在検証済みデータへ適用する旨を画面で明示する。未知view fieldは拒否する。明示nullは未選択、旧viewでの選択ID省略は従来の先頭行選択として扱う。

無効な表示条件では古い図・表・詳細を消し、保存を停止する。c下限>上限も拒否する。データsnapshotを残すため、通常操作の条件エラーは条件の修正で回復できる。

## 再現と検証

```sh
node verification/test_analysis.cjs
python -m unittest verification.test_analysis_numeric -v
python verification/browser_phase3_numeric.py \
  --browser /path/to/chrome-headless-shell --output /tmp/phase3-numeric-browser
```

既存JS10群を維持し6群を追加。Python Decimalによる197値の全比較行列（38,809組）、20,000の固定seed三つ組、実データの整数/非整数列を別参照と比較する。反対称性・推移性・同値類の整合を検査し、期待順を対象compareから作らない。通常の19統合工程へPython参照検査を組み込み、入力hashには.cjsも含める。

実HTTPブラウザコードは、旧app/contractsのgit blobと修正後の両方で実データ3ケースを検査する。旧版のX逆行21/29/4に対し、修正後は全系列・系列別で0を要求する。点数・レコードID・系列・polyline geometryとPython参照順を照合する。全13dataset×4グラフ×2尺度に、3つの実測数値X×全/分割系列×4グラフ×2尺度、10境界fixture、underflow、異常view、データ来歴変異、非同期、CSV/JSONL、メモ・表示復元を追加する。

整数/非整数X、巨大/微小値、線形/対数、集計/点描画、カテゴリ/数値系列という責務別に代表ケースを選ぶ。全数値列の軸直積や他ブラウザの全挙動を保証するものではない。正確な実行数・結果・source hashは`evidence/numeric-view/`とPR対応報告へ収録する。

## 保全と移行条件

指定123ファイル（powersum、formal、datasets、theory、references、experiments）のパス集合・bytes・SHA-256を前HEADと照合する。探索器、独立checker、数学命題、11生成入力、13dataset/16,921行、27既知レコード、48完全箱、文献・主張・DAGを変更しない。H304の訂正状態も維持する。
