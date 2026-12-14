# Phase 3確定記録

> 当時の検査範囲と結果を記録した資料。現在の実行方法は[再現手順](https://github.com/oz-coden/power-sum-equations/blob/main/guides/reproduction.md)を参照。

2026-12-10 JSTにPR #4をmerge commitでmainへ確定した。

| 項目 | 値 |
|---|---|
| PR | https://github.com/oz-coden/power-sum-equations/pull/4 |
| 最終監査HEAD | `bc356e18829324c8bf0efcb15b51ff0feebfaafc` |
| 最終監査tree | `de809fa7e175906573a51d6f8bb74534cd6aa3b0` |
| 監査時base | `22b752d377c88d158a4f67c0535f92e3f770f4de` |
| main merge | `86807274738f6c1a64dfbde16db1051931784b14` |
| merge tree | `de809fa7e175906573a51d6f8bb74534cd6aa3b0` |
| CI | push run48355314886 / PR run48355330691、両方success |
| マージ直前 | open、mergeable、競合なし、HEAD/base/tree一致 |
| 新ブランチ | `research/phase-4`、上記mergeから作成 |

[最終独立監査](https://github.com/oz-coden/power-sum-equations/pull/4#issuecomment-7574472383)はPASS、Critical/High/Medium/Lowすべて0、必須修正なし。main treeの一致によって、未監査の追加内容を混入していないことを確認した。監査対象を事後変更していない。

監査報告と添付ZIPを取得し、ZIP SHA-256 `74e5e3b7006875d0b411c64092e469807b35776cdaea06cf2ad55e1c86fdbb96`、収録181項目のhashを照合した。初回・再監査・修正報告も取得資料から参照した。第三者資料は元の権利条件に従うため、このPRへ全文・ZIPを再配布しない。
