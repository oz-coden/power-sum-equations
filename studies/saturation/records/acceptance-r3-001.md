# R3-001の正式確定

> 当時の検査範囲と結果を記録した資料。現在の実行方法は[再現手順](https://github.com/oz-coden/power-sum-equations/blob/main/guides/reproduction.md)を参照。

2026-12-12 JST、PR #8のHEAD `56cef7a18a9fe0b6b484f05db65d53af417e3a9b`、base `a9af8652f05c83cfdb0f2adc6d067745c44ef304`、tree `991210e8eb87e7548c068f10ac7ac5f3e2375dd1` と最終独立監査PASSを照合した。未監査追加変更なし、mergeable、push CI [48801588455](https://github.com/oz-coden/power-sum-equations/actions/runs/48801588455)・PR CI [48801598944](https://github.com/oz-coden/power-sum-equations/actions/runs/48801598944) はsuccess。指定HEADを条件としてマージした。

確定SHAは `5d93bd9f4fa3a280e08a44dbd3dbac0eb9778c1c`、treeは上記監査treeと完全一致する。確定mainから `research/r3-002-additive-saturation` を作成した。

[最終独立AI監査](https://github.com/oz-coden/power-sum-equations/pull/8#issuecomment-7625419358)はM01～M03解消・新規指摘0・必須修正0。[独立再現コード](https://github.com/oz-coden/power-sum-equations/pull/8#issuecomment-7625403760)への対応を保持する。旧生成source `a7fde6b26f062eee208cb0e0a148f018060fe48e`、旧保存source `307f27afacdfb5000366be57564e8b0e3bb688f5`、改訂source `3ba2fdff5e86ce14ee8b8b82f1a957ad0dc9d1ae`、新保存source `8c91cfc8eeca49be1123aff28df26f092d4c7e05`、archive・改訂receipt・保存証拠を変更しない。旧索引のpending表記は当時の状態として保存し、最終受入状態は本記録と監査報告で補足する。
