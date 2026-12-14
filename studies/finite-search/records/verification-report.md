# Phase 3検証報告（担当者自己検証）

> 当時の検査範囲と結果を記録した資料。現在の実行方法は[再現手順](https://github.com/oz-coden/power-sum-equations/blob/main/guides/reproduction.md)を参照。

この報告は実装担当者による自己検証。Phase 2の独立監査PASSをPhase 3の独立監査へ流用しない。Phase 3のmainマージには新たな独立監査が必要。

## 再現

Python 3.12+、`requirements-validation.txt`の固定依存、Lean 4.19.0を使用する。CFF schemaとLean archiveのSHA-256は既存CIと同じ値を検査する。

```sh
python -m pip install -r requirements-validation.txt
POWERSUM_LEAN=/path/to/lean-4.19.0-linux/bin/lean \
  python verification/run_phase3.py --cff-schema /path/to/cff-1.2.0.schema.json \
  --output /tmp/phase3-report.json
```

既存14統合工程に、新18テスト群、データ再生、Lean新3補題、仮説追加検証、再開demoの5工程を追加する。性能再測定は通常CIから分離する。保存報告の入力hashと、データmanifestの実装commit/blobを別に検査する。

## 検査内容

| 対象 | 検査 |
|---|---|
| N-L02 | 日本語/MarkdownのASCII IDを維持し、Unicode数値の隣接による部分抽出を拒否。37命題/16規則の既存参照一致 |
| 5探索方式 | m0/1/2/3/4/6、k0～4の全符号分割、3域、3商、c−2/0/2、H1。追加H5比較と全32述語maskを含む実解集合 |
| 部分和衝突 | 0次の256候補、1次の多重部分和等を全解出力で比較 |
| 対称性 | repeated basesの異なる軌道重み、storageの左右固定点、区画内の元代表 |
| 合同条件 | 法4/8等の依存した条件、suffixの上位近似、真の解を保持 |
| 算術/入力 | 巨大整数、m64、m65拒否、0^0、空和、全零、bool-as-int/NaN/不正法/範囲の拒否 |
| 被覆 | 小箱の候補集合・解集合の区画和。欠落、重複、端点、不正箱を拒否 |
| 再開/停止 | 各区画で反復停止、途中破棄、SHA/hash/設定不一致、内容改変、例外、atomic置換前の故障 |
| データ | 全CSV/JSONL読戻し、剰余別算術、120fiber familyの全列挙、商/述語/最小高さ/密度/間隔/頻度、40探索結果の完全再生 |
| 既存保証 | 受入済みmap46セルの全recordをそのまま輸入し照合。既存エンジン/59受入資産のbyte保全 |
| 文献/命題 | 旧台帳prefix保全、53文献/102主張、旧137＋拡張15=152ノードの非循環、出典・本文への追跡 |
| 形式検査 | 既存Lean16、新3の限定論理補題。既存Z3の3モデル |

通常証明T301–T307はコードと別に記述する。新Lean補題は必要条件からの排除、条件の論理積、disjointな二集合の排他性を表し、前提に正しい到達集合・区画を与えること自体は形式化していない。証明省略や独自公理を含むものを完全証明と扱わない。

## 歴史データと移行

Phase 0/1保護55ファイルと旧APIを維持する。Phase 2データ・証明書・命題・数学エンジンは監査SHAとbyte一致。N-L02の実装、継続検査器、workflow、append-only文献/主張/分野台帳のみ歴史source hashと異なるため、旧hashは指定commitのblobへ検査し、新版はPhase 3の入力hashと差分で検査する。旧source hashを新版の証明として使わない。新理論は拡張DAGに置き、旧DAGを保持する。

実ブラウザの結果、最終実行件数、性能要約は[結果](https://github.com/oz-coden/power-sum-equations/blob/main/studies/finite-search/papers/results.md)および保存実行報告を参照。CIの最終runはPRに記載する。

## 最終自己検証の記録

[保存実行報告](https://github.com/oz-coden/power-sum-equations/blob/main/studies/finite-search/checks/phase3-report.json)は`dc17a5ade0448a014c76e31cad1a6ab6db479c7d`の実装・データに対する再実行。旧14＋新5の19工程がPASS。既存49（N-L02の追加1件込み）＋新18の67 unittest群、Lean旧16＋新3の19補助命題、Z3 3モデル、27既知レコード、48完全箱を再検証した。13データセット16,921行、120fiber family、40探索結果、152ノードDAGが一致。Phase 0/1保護55ファイル、Phase 2の59選択資産と数学エンジンを保持した。

生成実装は`c5f9c27f2562afbcc754a48a5e47400abcb3d1c6`、入力hash/blobの照合はPASS。実装担当者の総合自己判定は**READY（独立監査への提出可）**。大規模探索の開始判定ではない。P0/P1は最小利用可能な成果を満たし、P2は契約65～99次・高度探索を保留する。

保存報告の後に、実際のprefix展開中の4位置（callback tick 2/7/19/43）へKeyboardInterruptを注入し、同一設定で再開した全解集合を照合する回帰を追加した。18テスト群の内訳は維持し、この追加経路は最終HEADのCIで再検査する。
