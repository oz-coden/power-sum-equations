# R3-005 M01 — 保存観察JSONの検証契約

対象は独立監査HEAD`d918a07db4c0d24b21af5171935c895a95fb6c33`の
[M01](https://github.com/oz-coden/power-sum-equations/pull/12#issuecomment-7652846737)。
数学結果の再研究ではなく、保存観察JSONの完全な検証と回帰の追加を行う。
独立差分再確認前に完了PASSやmainマージ可とは認定しない。

## 根本原因と契約

旧証拠checkerはartifact hash/容量とCSVの意味を検査する一方、JSONの
`generation_sha`以外の来歴を部分的にしか確認していなかった。
JSONの`input_hash`または`version`を誤値にしてZIPのhash/容量を再束縛すると、
復元できない観察設定でも証拠checkerがPASSを返した。

新しい共通検証`verification/r3_005_view.py`は、既存の9 fieldだけを扱う。

| field | 厳密型 | 必要条件 |
|---|---|---|
| version | str | source-bound galleryの正確な値 |
| P | int（bool不可） |37または127 |
| m | int（bool不可） | 対応するgalleryの12または42 |
| p,q | int（bool不可） | 各法の既存UI範囲0..6または0..12 |
| family_id | str | 対応するR3-004 live family |
| generation_sha | str | 旧live sourceの正確なSHA |
| input_hash | str | 旧live inputの正確なhash |
| origin | str | source-bound galleryの正確な文言 |

完全なfield集合を要求し、欠落・未知field・型の緩い同一視を拒否する。
期待値はbyte不変の`gallery-observations.json`をsource hashに束縛して取得する。
hashの文字種・長さが正しいだけでは受理しない。

単体のview妥当性と、保存ZIPの観察slot/CSVとの一致は別の検査である。
別の正常設定はUIで復元できるが、元の37/3/3または127/6/6のslotへ置換すると
`validate_pair`が拒否する。CSVは既存E01の全格子点・係数・剰余・被覆検証を維持する。
旧live sourceと新しいR3-005数学データsourceは同一視しない。

## 回帰と保存

既存74統合工程を維持し、Python7テストを同じunittest工程へ追加する。
Pythonは204+7=211件、JS190群、Lean24補助命題、旧Z3の3モデルを維持する。
別にCIのM01検査工程を一つ追加し、両例で計58のhash再束縛意味変異を検査する。
56 JSON変異と2 CSV入替である。単体UI契約では50異常JSONを拒否し、6正常別設定を
受理する。保存された観察slot/CSVに対しては58条件すべてを拒否する。

```bash
python -m unittest verification.test_r3_005_m01 -v
python -m verification.check_r3_005_evidence
python -m verification.r3_005_m01_rebinding --output /tmp/r3-005-m01
```

実HTTP/pinned Chromiumの既存runnerでも同じ56 JSON fixtureを入力し、Pythonとの
view判定一致、異常時の描画消去・保存停止、正常復旧を確認する。
保存JSONで要求するPython整数型は小数表記の数値を受理しない。JavaScriptのJSON.parseは
`3.0`と`3`を区別しないため、この字句上の差まで同じ挙動とは称さない。
新しい全434点の正常受入を確認し、JSON schemaを拡張しない。

旧`verification/evidence/r3-005/`は全バイト不変で保持する。
更新証拠は別の`verification/evidence/r3-005-m01/`へ保存し、実行source SHA/treeと
証拠追加後の最終HEADを区別する。数学データ・manifest・通常証明・SMT記録・L01も不変。
879追跡ファイル基準での変更は証拠checker、browser runner、統合runner、R3-005 workflowの
4ファイルだけ。旧822ファイルはすべて不変である。

sourceをcommitした後の保存手順は次のとおり。

```bash
python verification/run_r3_005.py --output /tmp/r3-005-self.json
python verification/browser_r3_005.py --browser-executable /absolute/path/chrome-headless-shell --output /tmp/r3-005-browser
python -m verification.build_r3_005_m01_evidence --validation-report /tmp/r3-005-self.json --browser-output /tmp/r3-005-browser --output verification/evidence/r3-005-m01
```

新証拠は37 source bindingと5 artifactを持つ。再束縛の実検査結果、修正前の再現記録、
正常例の出力、旧証拠との対応は同ディレクトリ群に別記録として保存する。
これは修正担当者の自己検証であり、新たな独立差分監査ではない。
