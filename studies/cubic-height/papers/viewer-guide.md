# 研究者向け画面

```sh
python pslab.py serve
```

現在版は **http://127.0.0.1:8765/analysis/r4-001.html**。最初は次数3、定数4で、p=1,q=3のセルを選ぶと新しい証人までの4段階が表示される。定数−4、p=3,q=1では左右交換による対応を追える。

- [現在版](https://github.com/oz-coden/power-sum-equations/blob/main/apps/viewer/r4-001.html)：252存在・320非存在・未判定0。
- [版切替リンク](http://127.0.0.1:8765/analysis/r4-001.html?version=phase5)：同じ画面でPhase4/5確定時の250/320/2を選ぶ。
- [監査済み旧画面](https://github.com/oz-coden/power-sum-equations/blob/main/apps/viewer/boundary.html)：旧HTML/JS/入力のbytesを変更せず保持。
- [主データのObservatory](http://127.0.0.1:8765/analysis/index.html?phase=4)：旧H5の元recordは変更していない。

新しい画面の「保証の版」で現在と過去を切り替えられる。各セルを選ぶとSubject、H5個数、各history node、H20不発の根拠、新証人、最小高さ34・H34全解への参照、置換・交換の元ノードが読める。252という値は指定572セルの存在保証件数であり、解の個数ではない。

現在版にR4追記があるのは2セルだけ。他570セルは旧3段階のまま現在保証を継承する。版と数学的時間を混同せず、旧版で未判定だった事実を保持する。有限全解6件を無限域全解数へ読み替えない。

既存の10推奨表示条件は[Phase5の案内](https://github.com/oz-coden/power-sum-equations/blob/main/studies/catalogue/papers/researcher-guide.md)とtoursから利用できる。L01修正により、点数上限による省略0と、prime-gcdの欠損18行による描画除外を区別した。欠損行も表・exportに保持される。
