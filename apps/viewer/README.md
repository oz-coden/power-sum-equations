# Power-Sum Observatory

> 現行の入口は [pslab.py](https://github.com/oz-coden/power-sum-equations/blob/main/guides/reproduction.md)。以下の旧構成のパスは実行用の論理名で、保存当時の操作例を含む。

有限探索の結果と剰余像の分布をローカルで観察できる。追加のPython runtime依存、CDN、外部アカウント、ビルド工程を必要としない。Python 3.12+と、BigInt/DecompressionStreamに対応する現行ブラウザを使用する。

```sh
python pslab.py serve
```

[http://127.0.0.1:8765/analysis/](http://127.0.0.1:8765/analysis/)を開く。サーバはloopbackにだけbindし、Ctrl-Cで停止する。file://で直接開くとfetchできない。port変更は`--port 8766`。

1. `constant-fibers`でn=2,p=1,q=1,H=6を選ぶ。cとcountを表示し、平方差の空白とc=0の重みを確認する。
2. `power-residues`でX=n、Y=modulus、色=residue_count、ヒートマップへ切り替える。法ごとの異なる規則をクリックして原レコードへ戻る。
3. `algorithm-performance`を同じn/H/quotientへ絞り、X=repeat、Y=total_seconds、系列=algorithmで反復値を比較する。
4. `forward-inverse`でn=64を選び、巨大cを詳細/エクスポートで確認する。グラフの近似座標から整数等式は判定しない。
5. 仮説メモを書き「表示条件・仮説メモを保存」。URLのhashにも表示条件が残る。台帳へ転記する際は対象・量化・反例探索・状態を追加する。

表示は散布図・折れ線・数値色ヒートマップ・X値別頻度、線形/正値対数、複数系列、ソート、ページング、全文検索、cのBigInt範囲、CSV/JSONLの抽出、原fileとrecord_idへの逆引きに対応する。ヒートマップの同座標に複数行があれば重なるため、パラメータを固定する。色は選んだ数値列で、系列色とは別。折れ線は同一系列のX順で接続するだけで補間定理を意味しない。

整数フィルタはBigInt、数値ソート/折れ線順は整数・小数・指数表記を同じ十進比較で扱う。表示とJSONL/CSVは元の値を保持し、座標と色だけNumber近似へ変換する。欠損・非数値・Number範囲外（overflow/underflow）・対数ゼロ/負値は理由と件数を表示する。一定軸は中央へ配置する。頻度は未使用Y列に依存せず全抽出行の厳密X/系列から集計し、対数Yを集計後の頻度へ適用する。有効点の先頭2,500点を描画し、全抽出行は表とexportに保持。集計行数・群数・描画点数を区別する。数GB級データのstreaming解析ではない。集計によって欠損や下界を正確値へ補完しない。

表示条件URLはversion 3、軸・系列・ソートfield、フィルタ値、c範囲、選択行、来歴を検証して復元する。不正条件は表示・保存を停止する。通常操作で選択行がフィルタ外になれば解除する。降順・昇順ラベルは復元後も実際の順序と一致する。来歴を含まない旧version 3の条件には、今回検証したデータへ適用した旨を表示する。

[データ辞書](https://github.com/oz-coden/power-sum-equations/blob/main/studies/finite-search/papers/data-dictionary.md)と[仮説台帳](https://github.com/oz-coden/power-sum-equations/blob/main/foundation/papers/conjectures/phase3-hypotheses.json)を併読する。`verification/browser_phase3.py`はPlaywright 1.62とChromiumによる任意の実ブラウザ検査。通常CIの必須依存にはしない。`--browser-executable /path/to/chromium`で別の実体を指定できる。検証hostがloopback通信を分離する場合は`--route-local-files --url http://localhost/analysis/`により、同じ静的bytesをPlaywrightのrequest routingで供給できる。保存画面・操作検査はheadless Chromium 136を使い、この方式で実行した。

読込み時に展開後JSONLのSHA-256と行数をmanifestへ照合し、不一致なら表示を停止する。再生成途中の版混在や高速なデータセット切替で別版を誤表示しない。CSVをExcel等へ入れる場合は大整数列を文字列としてimportする。IEEE浮動小数として読む処理系にはJSONLを推奨する。

監査対応後の[集計・描画・来歴契約](contracts.md)と[今回の検証証拠](https://github.com/oz-coden/power-sum-equations/blob/main/studies/finite-search/records/audit-remediation.md)を参照。読込みはschema/version、dataset識別、fields、bytes/hash/行数、行とmanifestの実装SHA/input_hashを検査し、search-resultsだけ明示した継承契約を使う。検証完了まで保存を停止し、表示条件・仮説メモには検証済みsnapshotの来歴を付ける。

## べき剰余像の広域データ

[http://127.0.0.1:8765/analysis/?phase=4](http://127.0.0.1:8765/analysis/?phase=4)で31datasets・143329summary行を法/次数familyごとに観察できる。初期ヒートマップは909点を省略なく表示。正確な剰余集合/fiberはhash検証後に必要部分だけ読込み、全抽出行の頻度集計と点描画の上限を区別する。[操作例・制約](https://github.com/oz-coden/power-sum-equations/blob/main/studies/finite-images/papers/observatory-guide.md)、[データ辞書](https://github.com/oz-coden/power-sum-equations/blob/main/studies/finite-images/papers/data-dictionary.md)、[検証画像](https://github.com/oz-coden/power-sum-equations/blob/main/archive/evidence/phase4/browser/residue-heatmap.png)を参照。Phase 3のデータ・数値比較契約を保持する。
