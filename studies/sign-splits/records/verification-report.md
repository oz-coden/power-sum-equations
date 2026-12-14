# R3-003検証報告

> 当時の検査範囲と結果を記録した資料。現在の実行方法は[再現手順](https://github.com/oz-coden/power-sum-equations/blob/main/guides/reproduction.md)を参照。

自己検証であり、独立監査ではない。自己判定は **READY（独立確認への提出可）**。最終提出HEADのpush/PR双方について、既存検証と新規検証が成功することをPR checksで確認する。結果は[PR #10](https://github.com/oz-coden/power-sum-equations/pull/10)にも記録する。

- 正式実験は別算術checkerまでPASS。5,596次数・法条件、1,134正確像代表、269,135集合、2,543CRT条件を照合した。
- 短い標準Pythonコードは(37,12)の反例と全frontierを再現。
- 新規11 unittestはPASS。同件数異集合、誤閾値、異Subject、欠落・真偽値型、hash再束縛、独立小箱オラクル、符号変換、一般探索の次数上限維持を含む。
- 新しい結果索引8ノード（通常証明7件＋有限反例1件）の依存DAGと、証明依存とは別の仮説含意グラフを保持する。
- 非阻害の証拠checker改善は別の追加checkerで実施。旧checker/証拠は不変。既知の保存reportの件数・入れ子PASS・export総数を交差確認する。全数学checkerを証拠checkerへ複製してはいない。
- 既存58dataset/243,378行と全監査済みファイルをGit blob単位で保全する。新しい研究成果は追加pathに限定。
- 通常証明の一般形式化は未実施。既存Lean24補助命題・Z3の3モデルは回帰対象に保持する。

保存検証sourceは `8d0a2b591bb6c521b068eeb30cade1826cb1d0ba`。6追加工程、11 unittest、4実HTTP/Chromium設定・213正確export行がPASS。補助検査はP03の155次数条件、P06の132代表、P07の68,782固定分割CRT個数を含む。旧55工程はローカルでもPASS、同じ旧資産のGitHub実行 `48920113518` の実artifactを取得して55工程・HEAD/tree・既存10画面/12変異を確認した。最終HEADの旧55＋新6工程、Python185件（旧174＋新11）、旧JS166群・Lean24・Z3の3モデル・旧28＋新4表示条件はpush/PR CIで追跡する。

[保存証拠](https://github.com/oz-coden/power-sum-equations/blob/main/archive/evidence/r3-003/README.md)は生成元と検証元を区別して21 source hash、全新規データhash、4保存artifactを束縛し、証拠checkerもPASS。最終提出HEADが保存sourceより後の場合でも、束縛された数学・実装ファイルのbyte一致を要求する。新規データに加えて旧データ・全720ファイルの保全を検査する。

失敗した初回実験は `execution-history/attempt-1-incomplete.json` に残し、成功扱いしない。
