# 計算結果の再現と保全

[研究テーマ](../studies/README.md)からIDを選ぶ。例として `check r4-001` は三次方程式の有限解と最小性を検査し、`experiment r4-001` はその計算を再生成する。読者向けの有限例だけを実行するには[各研究のZIP](research.md#読者向け配布)も利用できる。

### 保存資料をたどる

古いデータ辞書、証明・検証記録の相対参照やコマンドには、当時の論理パスが残っている。GitHubでは[参照先の対応表](../archive/README.md#保存資料からの参照先)を使える。次のコマンドは旧来の12研究と共通資料を論理配置で展開する。実行にはリポジトリ直下のCLIを使う。離散凹性の資料は独立している。

```bash
python pslab.py stage r3-005 --out build/reading
```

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

## 現行版の再現

作業ツリーをクリーンにし、同じcommitで空の出力先を使う。個別の研究は `all` をIDで置き換える。集計の既定モードは全研究を対象とする。

```bash
python -m unittest discover -s tests -v
python pslab.py integrity
python pslab.py compare
for action in check browser experiment; do
  python pslab.py "$action" all --cff "$cff" --browser "$browser" --out "build/runs/$action" || exit 1
done
python -m lab.measure build/runs --out build/summary.json
```

失敗した記録は診断用に残し、新しい出力先で再実行する。R3の事前校正はCPU競合に敏感で、時間超過を予測した場合は本計算へ進まない。保存表と生成表の数学的な内容をJSONLとCSVの両方で照合する。条件を変える研究は別IDにする。

## CIで再生成した成果物の転送確認

同じmainのcommitで Actions → Research → Run workflow を2回実施する。1回は candidate 空欄で全研究の実験、もう1回は登録済みID指定で単独候補を作る。以下は `r3-005` の例。

1. 両方のrunでHEAD、platform、全regressionとacceptanceの実行・成功を確認する。skip、部分出力、失敗時の診断用転送は対象外。
2. 各runの `formal` を別々にダウンロードする。空欄の結果は `build/full` 直下に研究IDの各ディレクトリ、指定分は `build/one` 直下に `candidate.json` と工程ディレクトリが来るように展開する。
3. 検証側は実行と同じSHAをcheckoutし、上記環境で次を実行する。検証には信頼できるコードと入力を使う。

```bash
python -m lab.measure build/full --formal all --out build/full-summary.json
python -m lab.measure build/one --formal r3-005 --out build/one-summary.json
```

4. 対象集合、revision、工程完了、ファイルのdigestと内容、候補の識別子と集計が一致したら、SHA・run URL・転送結果・確認結果を記録する。転送確認は数学的な主張の独立審査を兼ねない。

## 保全

全履歴を含むリポジトリと、確定に使った証拠を独立に保管する。Gitの例は `git bundle create ../research.bundle --all` と `git bundle verify ../research.bundle`。必要な訂正元オブジェクトは同梱の固定資料から一時領域に復元する。復元試験には新しいcloneで `integrity`、`compare` と対象研究の `check` を使う。
