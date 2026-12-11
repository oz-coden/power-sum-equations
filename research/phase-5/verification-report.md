# Phase 5 検証方法と報告

自己検証と独立監査を区別する。既存34工程を維持し、Phase5の保全・台帳・日英数式対応・単独再現・表示条件へ検査を追加する。完了時の実測結果は本ファイルと保存JSONに記録する。

実行：`python verification/run_phase5.py --cff-schema /path/to/schema.json --output /tmp/phase5-report.json`。Lean4.19.0とrequirements-validation.txtの固定依存を利用する。ブラウザはverification/browser_phase5.pyを参照。

保全の基準は監査対象30ebafa263148de6d1ba7dfdc0aa6a88b6f8aaecと、同じtreeのmerge77db92199a51b4156f501c6079980a1bf95c5be6。T412本文、元実験、探索器、既存UI、保存証拠はbyte不変を要求する。変更許容は状態台帳・追記文献・案内・CIの明示した8pathのみ。新規ファイルは別に検査する。
