# 研究の追加と再現

読者向けの資料は[テーマ別索引](../studies/README.md)にまとめている。研究の追加時は[公開資料の書き方](../CONTRIBUTING.md)を参照。

## 探索から確定まで

1. **探索**。使い捨ての計算は `build/explore/` へ置く。採用する例について定義域・順序・計数条件・停止理由を残す。
2. **仮説発見**。発見に使った入力、反例、訂正を記録し、確認用入力と分ける。
3. **証明**。仮定・結論・量化範囲を明示し、通常証明、形式化した補題、有限検査の適用範囲を分ける。
4. **正式実験**。入力・資源上限・停止条件を先にcommitする。生成コードと使用版を固定し、未完了を完全な否定判定に使わない。
5. **独立検証**。別の導出や列挙法を使う。正常例、境界違反、意味改変をテストする。実験コマンドには生成結果自体の検証も含める。
6. **レビュー**では、検証した版、対象、適用範囲と留保を明記する。


## 小さい例を一から動かす

空きブランチで以下を実行する。例は整数の平方の試験で、数学的な新規主張を登録しない。コマンドはリポジトリ直下から実行する。

```bash
python pslab.py new example-square
python pslab.py experiment example-square --out build/exploration
python pslab.py check example-square --out build/checks
git add studies/example-square registry
git commit -m "Register square fixture and independent multiplication check"
python pslab.py candidate example-square --out build/candidate
python -m lab.measure build/candidate --formal example-square --out build/summary.json
python pslab.py package example-square --out build/example.zip
```

例の生成値は `[4,9,25]`。検査側は乗算で再計算する。生成時の正確な入力は `study.json` のresourcesに登録する。各コマンドはshell文字列ではなく引数の配列で、`{out}`、`{browser}`、`{cff}` を指定できる。実験成果の既定出力先は作業領域の `generated/`。検証工程には実験で作成した実ファイルを渡す。単独の `check` でも新たに生成して次の検証工程に引き渡す。

### 新規研究の出力契約

`study.json` の `results.files` に `generated/` からの相対名と型を列挙する。型はJSON整数の `integer`、整数配列の `integers`、JSON辞書の `object` を利用できる。空配列は期待値が空配列のときだけ有効。複合データの必須キー、適用範囲、完了状態は検証器が独自に計算して辞書全体に含める。新しい型は共通契約と異常系試験の追加を要する。

`experiment` に生成コマンドを1件、`results.verify` に検証コマンドを登録する。いずれもPythonスクリプトまたは `python -m` で起動し、入口と推移依存を役割別に審査する。`check` はこの順の2件を自動で組み立てる。検証器は `--expected` で計画だけからファイル名をキーとする期待値辞書をJSON出力し、通常実行では受け取った実ファイルを検査して同じキーのSHA-256辞書をJSON出力する。標準出力と標準エラーは同一ログに入るため診断を成功時のJSONに混ぜない。補助的なブラウザ証拠の名前も `results.browser` に登録する。例の `scope`、平方の定義、検査の独立性は研究ごとのレビューで確認する。

`requires` は必要な直接依存先のIDだけを列挙する。`all` は一括指定の予約語。新規研究には `producer`、`oracle`、`check` を手入力しない。`package` は読者向け配布対象で、含めたPythonファイルを記載順に各ファイルのディレクトリから実行する手順が付く。登録ファイルの内容は実行時に読み取る。保存場所だけを変える場合は配置索引または `resources` のパスを更新する。

`candidate` はクリーンなGitで実験、検査、登録済みのブラウザ試験を実行し、全成功時に結果のSHA-256を含む `candidate.json` を発行する。研究で使う場合は証明・仮説・実験計画の追加と適用範囲の確認が必要。判定は常に独立監査待ち。

## 読者向け配布

```bash
mkdir -p build
python pslab.py package phase-5 --out build/note.zip
python pslab.py package r3-003 --out build/sign-splits.zip
python pslab.py package r3-004 --out build/order-three.zip
python pslab.py package r3-005 --out build/collisions.zip
python pslab.py package r3-006 --out build/r3-006.zip
python pslab.py package r3-007 --out build/r3-007.zip
python pslab.py package r3-008 --out build/r3-008.zip
python pslab.py package r3-009 --out build/r3-009.zip
python pslab.py package r4-002 --out build/r4-002.zip
python pslab.py package r4-003 --out build/r4-003.zip
python pslab.py package r4-004 --out build/r4-004.zip
```

展開先の `RUN.md` に記した順で実行する。Python 3.12 の標準ライブラリで検算できる。`provenance.json` は作成時のコミット、入力の識別子と配布ファイルのSHA-256を記録する。既存のZIPは上書きしない。

| 配布名 | 内容と照合範囲 |
| --- | --- |
| note | 日英ノートとPDF、原資料の対照、例外と補助計算。像数544件、一般式510件、漸化式109件の検査は対象が重なる |
| sign-splits | 法37・次数12の反例と最適性の議論、比較データ |
| order-three | 位数3の被覆と閾値、観測表。証明の極値に関する訂正を同梱のREADMEに記載 |
| collisions | 衝突の有限計数、素数冪、訂正記録と検算例 |
| r3-006 | [離散凹性](../studies/discrete-concavity/README.md)の証明、先行研究、閉形式の生成器と直接列挙。6,985分割を照合 |
| r3-007 | [合同方程式の解数分布](../studies/residue-counts/README.md)、二乗和と極値、同点の条件 |
| r3-008 | [均等方向の単調性](../studies/signed-monotonicity/README.md)、欠落軌道と最小反例 |
| r3-009 | [離散凹性の最小失敗次数](../studies/first-failing-degree/README.md)、35乗までの局所条件と積の検査 |
| r4-002 | [順逆計算量](../studies/inverse-complexity/README.md)の問題設定、分布と有限例 |
| r4-003 | [三次方程式の差と解の構成](../studies/cubic-constructions/README.md)、初期解と高さの分布 |
| r4-004 | [固定差2と整数点](../studies/gap-two/README.md)、解の代表と多項式族への制限 |

単独スクリプトが検算する有限例と、研究全体の再生成の範囲は異なる。後者には[再現手順](reproduction.md)の `experiment` を使う。配布の際は展開した資料、出典、権利表示、訂正と検査範囲を確認する。

## 正式な引数と補助証拠

各引数は空でない文字列とし、シェルを経由せず配列で渡す。登録時の変数は `{out}`、`{cff}`、`{browser}` のみ。値は実行時に必要なものを絶対パスへ解決する。空白・日本語も一つの引数に保つ。属性参照や添字、変換、未知の変数は使わない。入口の選択には変数を使えない。単独 check、候補、再検証で同じ展開規則を使う。期待値計算と検証の `{out}` は毎回別の空ディレクトリなので、期待値はそこに残った結果に依存させない。

`results.check` と `results.browser` に必須ファイルを列挙する。不要なら空配列にする。ファイルを宣言した役割にはコマンドが必要で、複数コマンドなら引数の `{out}/名前` またはその親ディレクトリから所有者を一意に決める。生成器は experiment でも動くため生成物を generated に限定し、検査補助ファイルは検証器に担当させる。自動ログ、副記録、receipt.json、binding.json、product 等の予約名や重複する出力先は使えない。

新規の JSON 補助報告はオブジェクトとし、`{"ok":true}` または `{"status":"PASS"}` の成功標識を含める。両方あれば両方必要。JSONL はオブジェクト列で空列を許す。CSV は一意な見出しと同幅の行を使う。テキストは非空、PNG は署名と終端、ZIP は構造を検査する。表示内容・実験固有の意味はコマンド側で検査し、不一致なら非ゼロで終了する。構造検査は実ブラウザの使用証明ではない。数学的な空集合は生成物の型に応じて空配列等で明示する。
