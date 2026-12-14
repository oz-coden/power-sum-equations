# Phase 4独立監査への対応

> 当時の検査範囲と結果を記録した資料。現在の実行方法は[再現手順](https://github.com/oz-coden/power-sum-equations/blob/main/guides/reproduction.md)を参照。

対象監査：[PR #5独立監査](https://github.com/oz-coden/power-sum-equations/pull/5#issuecomment-7583393047)、SHA `4761a76c8533973ee98ad7338d54f18154063d27`、tree `526134c029a58189a21920279aa017cf09b1276c`。監査結果はFAIL（Medium3件）。本対応は自己検証であり、独立差分再監査による合格を意味しない。

## 必須修正

| 指摘 | 修正 | 回帰検証 |
|---|---|---|
| M01：性能反例がH411に付く | 安定IDによるH409への登録。H409/H411の状態と旧履歴を保持し、訂正前後・理由・元dataset hashを履歴に追記 | 未知/重複ID、配列順変更、仮説追加、record/Subject/hash変異、H409/H411証拠入替え。別checkerによる中央値・意味対応 |
| M02：来歴・非負域違反を受入 | 主Observatoryのmanifest/row契約を再利用し、572Subjectの集合被覆、元入力/新保証hash、型、実次数・定数・非負性・項数・有限高さ、根拠と変換を検証 | JS38変異と実HTTP/Chromium23異常fixture。元2反例の拒否、既存snapshotの消去、再読込み回復 |
| M03：初期証人・中間履歴なし | 元データを保持し、初期242証人と全572×3段階を別保証層に追加 | H5別列挙・全証人代入、1716履歴ノード、6根拠ノード、全572セルの実ブラウザ詳細検査 |

元の性能2例は90.625%削減、direct/modular中央値がそれぞれ0.002520778000189239/0.0025830430001860805秒と0.002408030000196959/0.0024408090002907556秒である。元データは変更しない。これは予備的な実測上の不支持であり、普遍的優劣や計算量下界ではない。

[保証追跡設計](https://github.com/oz-coden/power-sum-equations/blob/main/studies/finite-images/papers/guarantee-tracing.md)は、数学的依存・データ来歴・引用・状態履歴を区別する。H20で0件でも大域unknownを維持する。大域存在証人にH5を誤って課さない。

| 段階 | 存在 | 非存在 | 研究内未判定 |
|---|---:|---:|---:|
| 初期 | 242 | 298 | 32 |
| 理論・有限追試後 | 246 | 320 | 6 |
| 文献伝播後 | 250 | 320 | 2 |

残る2セルは研究内の未判定であり、文献上の未解決問題とは表示しない。初期の証人選択はH5のorderedタプルで辞書順最初の1件で、全解集合の保存ではない。

## 補足研究

[R060と後続文献の比較](https://github.com/oz-coden/power-sum-equations/blob/main/studies/finite-images/papers/recurrence-literature-followup.md)、[T412候補の通常証明](https://github.com/oz-coden/power-sum-equations/blob/main/foundation/papers/theory/phase4-recurrence-supplement.md)を必須修正と分離する。T410は変更しない。p素数・正整数k・e≥k+1について漸化式の左右差を単元像数へ還元し、例外(2,2,3)の唯一性と安全範囲e≥k+2を通常証明の候補として記録した。

R061/R062の一般公式、非単元像の分割、式29の境界、指数0とTheorem1の適用範囲を比較した。173監査条件を再現し、1704像条件・217漸化式条件・1380公式照合を追加。新規性・優先権は未確定で、独立再監査待ちである。著者照会・外部発表は行っていない。

## 検証・再現・提出

`verification/run_phase4.py`は既存28工程と追加6工程を実行する。unittestは83既存＋6追加、JavaScriptは21既存＋40追加群。Lean24とZ3既存3モデルは変更しない。元の全剰余・全データchecker、4追試592704候補、文献伝播、旧13データセット16921行、27既知レコード・48完全箱・5方式も維持する。

CIは実HTTP/Chromiumによる境界正常572セルと異常23fixtureを追加実行する。`phase4-self-verification`と`phase4-boundary-browser`のartifactを出力する。主Observatoryの既存Phase3数値・来歴・非同期・失敗時保存停止とPhase4の31データセット利用はローカルブラウザ回帰でも確認する。

生成ソースを先にcommitし、新保証層はそのSHAへ束縛する。新保証生成SHA、補足有限検査生成SHA、最終提出HEAD、保存主データ生成SHA `c8f147b452271290dc98dd2c02b721495dee38f9`を区別する。元の31データセット143329行、正確pool10138行、T401～T411、性能値、旧216保護資産はbyte/hash比較で保全する。

最新の自己判定、実行対象SHA/tree、ローカル実行と最終push/PR CIの結果はPR #5の対応報告と保存実行証拠に記録する。数学的新規性の確定や大規模機能は必須条件に追加しない。mainマージ、正式な次段階移行、大規模探索は本対応の範囲外である。
