# 被覆・中断再開・停止

`operations/search_runs.py`は最初の座標をwidthごとの閉区間へ分ける。元の全座標箱とSubjectを固定し、side/storageも**元の箱に属する正規代表**を各区画で採否する。末尾区画は短くてよい。k=0は空タプル1点の唯一の区画、空基数集合かつk>0は0候補・0区画。

検査は、区間を昇順に並べた端点の連続性、同一の残り座標箱、IDの一意性を検査する。20,000候補以下は直積の候補集合も実際に作って、非重複和が元の集合と一致するか照合する。テストでは各商・各方式の区画解集合の和も直接全箱へ照合する。schema適合だけで被覆としない。T304参照。

チェックポイントはSubject、区画列、方式・法・limits、実装SHA、入力hashに束縛し、そのcanonical JSONのSHA-256を保存する。完了したprefix区画だけを独立再列挙して確定する。部分区画は破棄し、再開時に丸ごと再試行する。保存済みprefixの内容も再開時に再検査する。途中区画の小さなcursorやMITM tableの永続化は未実装なので、再開時にその作業が増える。

一時fileを同じdirectoryへ書きflush/fsyncし、atomic replace後directory fsyncを行う。置換直前の故障注入テストで旧checkpointのbyte保存を確認する。hashは事故・内容変更の検出であり署名や生成者認証ではない。呼出側が指定したSHA自体が実行プログラムの正しさを証明するわけではない。探索CLIの入力、出力、チェックポイントには別々のファイルを指定する。既存の同一ファイルを指す別名も拒否する。

探索CLIは実行に使うコードのファイル名とSHA-256の対応表から `implementation_sha` を計算する。入力JSONのハッシュも照合する。出典は初回の `origin` と直近の `provenance` にリポジトリのコミット（`source_revision`）と実行用の一時コミット（`projection_sha`）を記録する。文書だけが変わっても再開できる。実装や入力、方式、区画、資源条件が一致しない場合は拒否する。旧CLIのチェックポイントは作成時の版で再開する。直接APIで実装コミットを指定した場合は引き続きその一致を求める。

| 停止 | 状態 |
|---|---|
| complete | 全範囲を分類済み。有限個数は正確値 |
| solution_found | exists/oneのみ。1証人以上、上界不明 |
| candidate_limit | work上限。完全性なし |
| time_limit | cooperative経過時間上限。完全性なし |
| resource_limit | entries上限。byte RAM上限とは別 |
| user_interrupt | callback / KeyboardInterrupt / 区画数での試験停止 |
| exception | runが最後の安全なprefixを保存し、例外を再送出 |

未完了の全箱についてclassified/unprocessedはnullとし、正確な未処理数を偽装しない。完了prefixの候補数は保存区画から正確に計算できる。中断中に見つけた部分区画の証人を最終成果へ追加しない。正常完了・候補/時刻/entry/cancel停止、複数区画ごとの反復再開、異なるSHA・Subject・設定・hash・破損の拒否を検査する。

独立再列挙checkerの上限は1区画200,000候補。探索器自身の上限2,000,000より狭い。区画ごとのreplayが可能な範囲を選ぶ。巨大探索全体の軽量な被覆・計算証明書にはまだなっていない。
