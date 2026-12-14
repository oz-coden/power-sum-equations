# R3-005 保存入力の契約と再現

対象は [独立差分監査のM02・M03](https://github.com/oz-coden/power-sum-equations/pull/12#issuecomment-7654346131) と同じ観察CSVの列構造。旧監査HEADは `3253118641bc80baf3dad53bad45c0844a640299`。その親の検証sourceは `339012e43babd9bd44dae908103b48c10d318212`。この修正の自己検証と独立再確認を区別する。

## 保存側の処理順序

1. manifest・固定source・データ・各artifactのhashと容量を照合する。ZIPは照合したバイト列から開く。
2. ZIP中央ディレクトリで `37-3-3` と `127-6-6` の各 `.json`・`.csv` が各1件だけあることを確認する。ディレクトリや別表記は不可。名前の正規化・NUL切り詰め前の情報も照合してから各ZipInfoを最後まで読む。順序は自由。
3. JSONはBOMなしUTF-8の単一値。辞書を構成する前に全階層でデコード後のキー重複を拒否する。非標準定数、浮動小数への変換で非有限となる数、不正構文も拒否する。保存viewは既存9 fieldのオブジェクトだけで、整数型・範囲・Subject・来歴・slotを検査する。gallery・検証報告・参照JSONL・各manifestも同じ厳密デコーダを通す。record_idの重複も索引作成時に拒否する。
4. CSVはUTF-8、headerは順に u, v, residue, positive_counts, negative_counts。全行5セル、空セル・反復header不可。改行と引用符はcsv.readerで解析し、行幅を確認してから対応付ける。続いて既存E01の整数表記・正負係数・予算・格子点・剰余・重複・全域被覆を照合する。

実UIのJSON.parseは同名キーの最後の値を使い、3.0を3と同じNumberとして扱う。保存側は検証前の情報消失を避け、生成された整数型を保つため、これらを拒否する。UIはZIPやCSVを取り込まない。不正UTF-8・UTF-16の4件は保存バイト列だけで検査する。実UIでは46件を再直列化せず復元欄に直接渡し、入力欄の値、描画、保存可否と正常復旧を確認する。従来の56件と全218設定は別集計。

## 再現

Python 3.12を通常モードで使用する。履歴を含めてcheckoutする。最終版の証拠は `verification/evidence/r3-005-inputs/` にあり、過去の証拠ディレクトリは変更しない。

```bash
python -m unittest verification.test_r3_005_inputs -v
python -m verification.check_r3_005_evidence
python -m verification.build_r3_005_inputs
python -m verification.r3_005_m01_rebinding --output /tmp/r35-m01
python -m verification.r3_005_input_regression --output /tmp/r35-inputs
```

旧58件は元の4件を含む。inputs/report.json の audit40 は独立監査の追加40件、new は92件。各例で変更済みZIPのhash・bytesをmanifestに再束縛し、期待した解析・意味検査での拒否を要求する。inputs/rebound.zip は変異したZIP本体132件を格納する。M03で意図的に重複させた名前を保持するため内側のZIPを展開・再圧縮しない。m01/には従来の検査報告と58件の置換payloadを保存する。

修正前は旧監査HEADの使い捨てcheckoutを用いる。before.jsonの各case名に .zip を付けた内側ZIPで旧r3-005-m01/browser-exports.zipを置換し、同階層のmanifest.json中の対応artifactをbefore.jsonのartifactに置換する。通常CLIでPASSとなる。最終版では同様にr3-005-inputsの一時複製へ適用し、当該JSONまたはZIP構造で拒否されることを確認できる。下記の関数は作業中の証拠を上書きしない。

```python
import json, shutil, tempfile, zipfile
from pathlib import Path
from verification import check_r3_005_evidence as checker

# evidence は最終版にある r3-005-inputs の絶対パス
def reproduce(evidence):
    source = checker.E
    try:
        with zipfile.ZipFile(evidence / 'inputs/rebound.zip') as z:
            for case in json.loads((evidence / 'before.json').read_bytes())['cases']:
                with tempfile.TemporaryDirectory() as td:
                    dest = Path(td) / 'copy'
                    shutil.copytree(source, dest)
                    (dest / 'browser-exports.zip').write_bytes(z.read(case['case'] + '.zip'))
                    path = dest / 'manifest.json'
                    m = json.loads(path.read_bytes())
                    m['artifacts']['browser-exports.zip'] = case['artifact']
                    path.write_text(json.dumps(m))
                    checker.E = dest
                    try:
                        print(case['case'], checker.check()['status'])
                    except ValueError as error:
                        print(case['case'], type(error).__name__, str(error))
    finally:
        checker.E = source
```

## 検証sourceからの保存手順

manifestのsource_shaを別の空のworktreeへcheckoutする。WORKは作業ディレクトリ外の空ディレクトリを指す。最終版のbefore.jsonをWORKにコピーする。公式Chrome for Testing 136.0.7103.25、Playwright 1.62.0、ZIP SHA-256 と実行ファイルは .github/workflows/r3-005.yml に従う。

```bash
python verification/run_r3_005.py --output "$WORK/self.json"
python -m unittest verification.test_r3_005_inputs -v >"$WORK/unittest.log" 2>&1
python verification/browser_r3_005.py --browser-executable "$CHROME" --output "$WORK/browser"
python -m verification.build_r3_005_inputs --build "$WORK"
```

各回の所要時間、ZIPの時刻、描画環境は変動し得る。保存手順ではsourceを確定してから実行し、証拠は次のcommitで追加する。前回までの保存物、旧系列checker、教材JS、数学生成器、ZIP一般の安全性は修正対象外。旧58変異生成器は厳密検査済みの正常原本を読み、変更した証拠を現行checkerで再検査する。入力契約は新しいR3-005保存検証経路に限る。
