# 研究の追加と再現

## 探索から確定まで

1. **探索**。使い捨ての計算は `build/explore/` へ置く。採用する例について定義域・順序・計数条件・停止理由を残す。
2. **仮説発見**。発見に使った入力、反例、訂正を記録し、確認用入力と分ける。
3. **証明**。仮定・結論・量化範囲を明示し、通常証明、形式化した補題、有限検査の適用範囲を分ける。
4. **正式実験**。入力・資源上限・停止条件を先にcommitする。生成コードと使用版を固定し、未完了を完全な否定判定に使わない。
5. **独立検証**。別の導出や列挙法を使う。正常例、境界違反、意味改変をテストする。実験コマンドには生成結果自体の検証も含める。
6. **独立監査**。候補のcommit・treeと証拠をレビューする。実装者の出力だけで監査済みにしない。
7. **確定**。監査対象と確定treeを照合して、索引に監査URL、対象、留保、再現手順、証拠hashを残す。マージと確定は手動。

## 小さい例を一から動かす

空きブランチで以下を実行する。例は整数の平方の試験で、数学的な新規主張を登録しない。コマンドはリポジトリ直下から実行する。

```bash
python pslab.py new example-square
python pslab.py experiment example-square --out build/exploration
python pslab.py check example-square --out build/checks
git add studies/example-square registry
git commit -m "Register square fixture and independent multiplication check"
python pslab.py candidate example-square --out build/candidate
python pslab.py package example-square --out build/example.zip
```

例の生成値は `[4,9,25]`。検査側は乗算で再計算する。生成時の正確な入力は `study.json` のresourcesに登録する。各コマンドはshell文字列ではなく引数の配列で、`{out}`、`{browser}`、`{cff}` を指定できる。実験成果の既定出力先は作業領域の `generated/`。検査は別のクリーンな作業領域で実行するため、確認対象を登録するか、例のように検査内で再生成する。

`requires` は既存研究のID、`producer` と `oracle` は数学コードの入力名、`package` は読者向け配布対象。版を更新し `python pslab.py lock` を実行後、lockの差分をレビューする。保存先だけの変更はlocationsまたはresourcesの値を編集する。入力名、版、digest、利用コードは保つ。

`candidate` はクリーンなGitで実験、検査、登録済みのブラウザ試験を実行し、全成功時に結果のSHA-256を含む `candidate.json` を発行する。研究で使う場合は証明・仮説・実験計画の追加と適用範囲の確認が必要。判定は常に独立監査待ち。

## 読者向け配布

```bash
mkdir -p build
python pslab.py package phase-5 --out build/note.zip
python pslab.py package r3-005 --out build/collisions.zip
```

Phase 5は日英の訂正ノート、参考資料、反例・有限検査を含む。R3-003〜005は個別の通常証明、必要データ、標準ライブラリのみの最小例を含む。展開してRUN.mdを参照する。provenance.jsonにファイルごとのSHA-256を記録する。最小例の主張範囲は全データの再計算より狭い。その他の研究は配布セット未指定。配布前に引用・権利と訂正履歴を確認する。CLIは投稿や外部送信を行わない。
