# R3-004正式確定

> 当時の検査範囲と結果を記録した資料。現在の実行方法は[再現手順](https://github.com/oz-coden/power-sum-equations/blob/main/guides/reproduction.md)を参照。

PR [#11](https://github.com/oz-coden/power-sum-equations/pull/11)のHEAD`d257b6e62668d8a0bbc757baf698711b899ddfff`、base`e20707b9d04a897006a57633c0c9a6426b507308`、tree`e33b45e8fb9a558205e1b6925539055b1aea4f5b`を実APIで照合した。[最終独立AI監査](https://github.com/oz-coden/power-sum-equations/pull/11#issuecomment-7647924745)はPASS・必須修正0。最終push CI 48941468764/48941468771/48941468866、PR CI 48941480427/48941480345/48941480396はいずれもsuccess、mergeable=true、未監査の追加変更なし。

merge方式で確定SHA`083e50b9e0e658050adb135a097ec929fa3cdcbd`を得て、treeが監査対象と完全一致することを再確認した。このmainから`research/r3-005-order-three-collisions`を作成した。独立評価は追加overlayで関連付け、当時のowner評価状態は保持する。大規模未知整数探索への実行許可ではない。
