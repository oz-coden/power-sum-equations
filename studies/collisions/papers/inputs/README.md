# 保存入力の契約と再現

格子点の観察結果を保存した ZIP について、JSON と CSV の構造、係数、剰余、格子点の被覆を確認する。

## 保存側の処理順序

1. manifest・固定source・データ・各artifactのhashと容量を照合する。ZIPは照合したバイト列から開く。
2. ZIP中央ディレクトリで `37-3-3` と `127-6-6` の各 `.json`・`.csv` が各1件だけあることを確認する。ディレクトリや別表記は不可。名前の正規化・NUL切り詰め前の情報も照合してから各ZipInfoを最後まで読む。順序は自由。
3. JSONはBOMなしUTF-8の単一値。辞書を構成する前に全階層でデコード後のキー重複を拒否する。非標準定数、浮動小数への変換で非有限となる数、不正構文も拒否する。保存viewは既存9 fieldのオブジェクトだけで、整数型・範囲・Subject・来歴・slotを検査する。gallery・検証報告・参照JSONL・各manifestも同じ厳密デコーダを通す。record_idの重複も索引作成時に拒否する。
4. CSVはUTF-8、headerは順に u, v, residue, positive_counts, negative_counts。全行5セル、空セル・反復header不可。改行と引用符はcsv.readerで解析し、行幅を確認してから対応付ける。続いて整数表記・正負係数・予算・格子点・剰余・重複・全域被覆を照合する。

実UIのJSON.parseは同名キーの最後の値を使い、3.0を3と同じNumberとして扱う。保存側は検証前の情報消失を避け、生成された整数型を保つため、これらを拒否する。UIはZIPやCSVを取り込まない。不正UTF-8・UTF-16の4件は保存バイト列だけで検査する。実UIでは46件を再直列化せず復元欄に直接渡し、入力欄の値、描画、保存可否と正常復旧を確認する。従来の56件と全218設定は別集計。

## 再現

[準備手順](../../../../guides/reproduction.md)に従い、リポジトリ直下で次を実行する。検査用入力は実験の表や公開用ファイルと別に出力される。

```bash
python pslab.py check r3-005 --out build/input-check
python pslab.py browser r3-005 --browser "$browser" --out build/input-browser
```
