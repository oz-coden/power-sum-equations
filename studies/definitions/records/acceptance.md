# Phase 0確定記録

> 当時の検査範囲と結果を記録した資料。現在の実行方法は[再現手順](https://github.com/oz-coden/power-sum-equations/blob/main/guides/reproduction.md)を参照。

2026-12-08 JST、PR #1のHEADが独立監査対象 `be7f8ed782423dbe1715992dbf60f21b0aab9850` と一致することを確認した。最終[独立差分監査](https://github.com/oz-coden/power-sum-equations/pull/1#issuecomment-7488298058)はPASS、必須3修正はRESOLVED、新規指摘・回帰なし。

push CI run `47861306733` とpull_request CI run `47861325851` の成功を確認して、expected SHAを指定して[PR #1](https://github.com/oz-coden/power-sum-equations/pull/1)をmainへマージした。

- 監査済み内容SHA：`be7f8ed782423dbe1715992dbf60f21b0aab9850`
- mainへのマージSHA：`684da2f2a9bcccf39b86fa30742389abbb22d5bb`
- Phase 1の起点：上記mainから`research/phase-1`

Phase 0の既存報告にある「再監査待ち」は作成時点の履歴であり、この確定記録が現在の採用状態を示す。監査済みの既存CSV・定義・検証報告を遡って別の結果に書き換えない。未知領域の大規模探索許可は含まれない。
