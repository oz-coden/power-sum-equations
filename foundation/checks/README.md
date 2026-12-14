# 数学資料の検査

リポジトリ直下で `python pslab.py integrity` を実行すると、登録ファイル、算術コードの依存関係、文献と主張の参照、公開文書のローカルリンクを検査する。 `python pslab.py compare` は実験の主表と台帳を集計する。

[再現環境](../../guides/reproduction.md)を準備した後、[研究テーマ](../../studies/README.md)の ID を指定して検算できる。以下は正整数の既知解と、推論証明書の例である。

```sh
python pslab.py check phase-0 --out build/known
python pslab.py check phase-2 --out build/inference
```

[形式化の範囲](../formal/README.md) · [検査結果の読み方](../../guides/guarantees.md)
