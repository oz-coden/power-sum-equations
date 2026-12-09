# Power-Sum Observatory

実際のPhase 3データをローカルで観察する最小分析環境。追加のPython runtime依存、CDN、外部アカウント、ビルド工程を必要としない。Python 3.12+と、BigInt/DecompressionStreamに対応する現行ブラウザを使用する。

```sh
python analysis/serve.py
```

[http://127.0.0.1:8765/analysis/](http://127.0.0.1:8765/analysis/)を開く。サーバはloopbackにだけbindし、Ctrl-Cで停止する。file://で直接開くとfetchできない。port変更は`--port 8766`。

1. `constant-fibers`でn=2,p=1,q=1,H=6を選ぶ。cとcountを表示し、平方差の空白とc=0の重みを確認する。
2. `power-residues`でX=n、Y=modulus、色=residue_count、ヒートマップへ切り替える。法ごとの異なる規則をクリックして原レコードへ戻る。
3. `algorithm-performance`を同じn/H/quotientへ絞り、X=repeat、Y=total_seconds、系列=algorithmで反復値を比較する。
4. `forward-inverse`でn=64を選び、巨大cを詳細/エクスポートで確認する。グラフの近似座標から整数等式は判定しない。
5. 仮説メモを書き「表示条件・仮説メモを保存」。URLのhashにも表示条件が残る。台帳へ転記する際は対象・量化・反例探索・状態を追加する。

表示は散布図・折れ線・数値色ヒートマップ・X値別頻度、線形/正値対数、複数系列、ソート、ページング、全文検索、cのBigInt範囲、CSV/JSONLの抽出、原fileとrecord_idへの逆引きに対応する。ヒートマップの同座標に複数行があれば重なるため、パラメータを固定する。色は選んだ数値列で、系列色とは別。折れ線は同一系列のX順で接続するだけで補間定理を意味しない。

整数フィルタ/整数ソートはBigInt、表示とJSONL/CSVは元の十進文字列。座標と色だけNumber近似に変換する。欠損は非表示、対数の零・負値は非表示件数を表示する。先頭2,500点を描画し、全抽出行は表とexportに保持。数GB級データのstreaming解析ではない。集計によって欠損や下界を正確値へ補完しない。

[データ辞書](../research/phase-3/data-dictionary.md)と[仮説台帳](../research/conjectures/phase3-hypotheses.json)を併読する。`verification/browser_phase3.py`はPlaywright 1.62とsystem Chromiumによる任意の実ブラウザ検査。通常CIの必須依存にはしない。
