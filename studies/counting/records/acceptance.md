# Phase 1確定記録

> 当時の検査範囲と結果を記録した資料。現在の実行方法は[再現手順](https://github.com/oz-coden/power-sum-equations/blob/main/guides/reproduction.md)を参照。

2026-12-08 JST、[PR #2](https://github.com/oz-coden/power-sum-equations/pull/2)のHEADが監査対象`261f1f2df0d2824c0804e128b967fc75ef045360`と一致し、未監査差分がないことを確認した。[独立監査](https://github.com/oz-coden/power-sum-equations/pull/2#issuecomment-7499719812)はPASS、Critical/High/Medium=0、Low=1、必須修正なし。push CI 47939623585とPR CI 47939630507はsuccess、mainとの競合なしを確認し、expected HEADを指定してマージした。

- 監査済み内容SHA：`261f1f2df0d2824c0804e128b967fc75ef045360`
- main確定・マージSHA：`06bc12be7d831407ac596cb29105a5da8bacf02a`
- Phase 2ブランチ：このmainから`research/phase-2`

監査報告書のSHA-256は`4a2c13a0cfbd14a54acb07faf9ac5d0b5d2843261d048be51b2462d1c7f8b55b`、検証ZIPは`0906049e4619300949945b688bd53c88b4c71f3e5c5ffd3aa4526f267d633e95`。取得後に一致を確認し、ZIP内31ファイルのmanifest hashも検査した。監査対象を別worktreeでcheckoutして、追加5,312問題・625合同証明書等の独立コードを再実行しPASSを再現した。これは既存独立コードの担当者側再実行であり、新しい独立監査ではない。

監査済みT101～T116・Phase 1データ・自己検証報告は当時の正域/v1契約を表す履歴として保つ。「監査前」という過去報告の状態は、この確定記録で更新する。Low L01と新たな研究仕様はPhase 2の変更として扱う。大規模探索は引き続き許可範囲に含まれない。
