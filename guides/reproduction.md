# 実行・再現・バックアップ

## Linuxでの準備

Python 3.12、Node 22、Git、zstd、unzip、curl、Chromiumの実行に必要なシステムライブラリを使う。浅いcloneでは履歴照合ができない。GitHub Actionsではcheckoutのfetch-depthを0にする。オンライン準備は以下の一回。

```bash
python -m venv .venv
source .venv/bin/activate
export RUNNER_TEMP="$(mktemp -d)"
bash ci/toolchain.sh
export POWERSUM_LEAN="$RUNNER_TEMP/lean-4.19.0-linux/bin/lean"
browser="$RUNNER_TEMP/chrome-headless-shell-linux64/chrome-headless-shell"
cff="$RUNNER_TEMP/cff.json"
```

CFF 1.2.0、Lean 4.19.0、Chrome Headless Shell 136.0.7103.25は取得後にSHA-256を照合する。Pythonの直接依存は固定、推移依存とOS全体の同一性までは固定していない。オフライン利用時は取得済みの環境、キャッシュ、完全なGitオブジェクトを保持する。ブラウザ検査はloopbackを使う。

## V2の全体回帰

```bash
python -m unittest discover -s tests -v
python pslab.py integrity
python pslab.py compare
python pslab.py check all --cff "$cff" --browser "$browser" --out build/live
python pslab.py browser all --cff "$cff" --browser "$browser" --out build/ui
python pslab.py experiment all --cff "$cff" --browser "$browser" build/replay
```

同一出力先への再実行は拒否する。失敗時はその実行のreceiptとログを残し、原因を調べたうえで別出力先で再開する。R3の校正はCPUの競合に敏感で、実行予測超過時には本計算へ進まない。主表の再生成時はJSONL、CSVの両方について保存表の対応する行と数学的な内容が一致するかを検査し、実行条件を変えた追試は新しい研究IDで扱う。

## 旧確定版

```bash
python pslab.py snapshot --out build/v1
git -C build/v1 rev-parse HEAD 'HEAD^{tree}'
python pslab.py history --out build/history --cff "$cff" --browser "$browser"
```

snapshotは全921パスを検証してdetached checkoutを作り、履歴外の35オブジェクトをハッシュ検証して追加する。historyは別途クリーンなcloneを用意する。単独実行は `--group verify`、`r3-003`、`r3-004`、`r3-005` のいずれかを指定する。verifyはPhase 0からR3-002までの55工程を委譲する。監査記録は[索引](../archive/index.json)を参照。

## 長期保全

全履歴bundleの復元をV1で試験した。任意の現在ブランチからは次のように対象commitを一時的な別cloneのローカルブランチに置く。リポジトリ本体のrefは変更しない。

```bash
mkdir -p build
git clone --no-local --no-checkout . build/source-copy
git -C build/source-copy branch frozen-v1 7e71cd513602f7ad62f08b4097acfd601d88c39f
git -C build/source-copy bundle create ../v1.bundle frozen-v1
git bundle verify build/v1.bundle
sha256sum build/v1.bundle
git clone -b frozen-v1 build/v1.bundle build/restored
git -C build/restored fsck --full
(cd build/restored && python verification/import_r3_001_history.py)
```

実施済みはGit内の履歴・検証証拠の保持、一時bundle作成、復元、fsck、証拠検査まで。外部保管や定期保全は未実施。長期運用ではbundle、ハッシュ目録、監査本文、ツールチェーン、Python wheel一式を別媒体2系統へ保存し、定期的に独立復元を試す。PRコメントのURLやGitタグだけでは、サービス消失や履歴削除に耐えられない。

## 実行記録の集計

`python -m lab.measure build/runs --out build/summary.json` で、`build/runs/{check,browser,experiment}/<研究ID>/` と `build/runs/historical/<群名>/` に集めたreceiptと成果物を照合する。historicalは4群を個別に再現した出力を使う。成功したコマンド列、出力hash、現行研究のlock、主行数を検査する。署名された第三者証明ではない。

集計には生成時と同じcommitを使用し、追跡ファイルを変更しない。`receipt-4` と `historical-4` は `binding.json`、各ログと同名の `.log.json`、宣言した全証拠と一緒に保存する。実験の `product/` は空の出力先から作った一式を含む。旧receiptを新版として集計することはできない。現行の集計では研究の再展開と独立検査器の再実行を伴うため、検査器と依存を事前にレビューする。

第4版では Phase 4 の `handoff/manifest.json` と新規研究の check の `check-product/` も保存する。実行 ID の重複、工程単位の欠落、上限超過がある場合は一式を成功として公開しない。失敗ディレクトリは診断用に分離し、新しい出力先へ最初から実行する。集計時の再実行にも必要な外部ツールのパスを利用可能にしておく。履歴の複合実行を一括集計するには、4群をそれぞれの群名で個別に保存する。GitHub の手動 acceptance と formal 転送は標準ブランチへの統合後に別途確認する。


## 正式実行の引数と統合後の確認

CIはcheck・browser・history・候補・全再生成に同じ準備済みの両パスを渡す。単独実行も次の形に統一できる。
未参照の引数は不要。参照する引数の欠落は展開時にエラーとなる。出力先は実行ごとに分ける。

```bash
study=phase-0
for action in check experiment candidate; do
  python pslab.py "$action" "$study" --cff "$cff" --browser "$browser" --out "build/single-$action"
done
python pslab.py browser phase-4 --cff "$cff" --browser "$browser" --out build/single-ui
```

U01は独立受入後、通常のMerge Commitで統合したmainの同じSHAで確認する。
Actions → Research → Run workflowをcandidate空欄と登録済みID指定で各1回起動する。
platform・regression・historicalの成功、acceptanceの実行と成功、両方のformalをダウンロードして照合する。
空欄時は全研究のexperiment、指定時は対象の候補と各必須工程についてrevision・対象・PASS・ファイルdigestを再検査する。
上流失敗によるskip、実行失敗、転送失敗、空・部分出力は不可。always()による診断用転送だけでは成功としない。
両方の確認完了まで新規数学成果は確定しない。
