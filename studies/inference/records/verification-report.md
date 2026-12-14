# Phase 2 監査対応後の担当者自己検証

> 当時の検査範囲と結果を記録した資料。現在の実行方法は[再現手順](https://github.com/oz-coden/power-sum-equations/blob/main/guides/reproduction.md)を参照。

初回の独立監査はFAIL（High 4 / Medium 2 / Low 1）。初回修正後の独立再監査もFAIL（Medium 1 / Low 1）となり、[残存依存指摘の修正](dependency-remediation.md)を追加した。[監査対応記録](audit-remediation.md)に従って7件を修正した。本報告と機械可読reportは修正担当者による自己検証であり、独立再監査ではない。

## 統合検証

固定したCFF schema、Lean 4.19.0、requirements-validation.txtの依存を用い、旧10＋追加4の計14コマンド群を実行する。全結果と入力hashの正本は[phase2-report.json](https://github.com/oz-coden/power-sum-equations/blob/main/studies/inference/checks/phase2-report.json)。最終HEADとCIの結果はPRの対応報告へ記録する。

| 検査 | 範囲 |
|---|---|
| 旧unittest | Phase 1の14群。正域・v1 request/証明書の互換性 |
| 元のv2 unittest | 14群。1800箱、2400局所証明書、3600大域ガード、1440有限計数、852変換入力等 |
| 監査対応unittest | 10群。0次8640照会、符号付き2304照会、全32述語組合せ・全商・3域、列挙上限の前後、2000個のseed固定追加比較、公開CLI、異常系 |
| 残存依存unittest | 追加10群。種別/位置付きmap・view参照、全137始点BFS、日本語ID・未知ID・分類変異、schema参照field、保証不変性 |
| 7指摘の再現 | reproduce_phase2_findings.py --expect-fixed。元SHAでの修正前結果も保存 |
| 保存v2データ | 46セル・86保証、7断面/189 member record、19推論証明書/16規則、局所4件、3schema |
| 依存 | 137ノードDAG、37命題の本文参照/台帳、16規則の対応、T201/T206等7始点の種別付き成果物逆引き |
| 旧成果 | 27既知レコード、48完全箱、旧6証明書、保護55ファイル、台帳prefix、歴史blobのhash |
| 形式検証 | Lean旧9・新7補題、Z3旧3モデル。保証範囲は従来どおり |

上記の各有限検査はパラメータや箱を重複させて異なる性質を検査しており、件数を独立な一意の数学問題数として合計しない。参照算術・述語・商代表の計数は比較対象の出力を正解としていないが、この自己検証を独立AI監査や専門家査読へ読み替えない。

## 反例の修正後の結果

| 指摘 | 結果 |
|---|---|
| H01 | 非負0次2対0・H=1000・sideは501501。storageの適切な商も独立計数。偽の1002001は拒否 |
| H02 | 固定/軸p/qと全符号分割の量化の併用を拒否。適切な全分割は∀no、∃yes |
| H03 | 補助整数の大箱はunknown、upper=null。小箱は絶対値範囲の直接列挙と一致 |
| H04 | 元が非空の場合だけ高さ/gcd保存。空→非空全零はnull→0、空のままはnull |
| M01 | T201→T202/C073、T206→T210/C081を含む影響を検出。保証・必要条件・未解決情報・引用を区別し、保存セル・図表・証明書も索引化 |
| N-L01 | 日本語隣接・Markdown内IDも抽出し、未知ID/誤分類を拒否。37命題・16規則を再レビュー |
| M02 | 完全な公開検査が不正型・未知field/status・未知/不適切な参照を拒否 |
| L01 | 高さ60はresource_limit。出典付き未解決metadataは一致する大域Subjectに限定 |

横断点検による旧T108の非空条件の補足は[legacy-clarifications](https://github.com/oz-coden/power-sum-equations/blob/main/foundation/papers/theory/legacy-clarifications.md)へ記録した。旧の保護本文や空の属性定義を変更していない。

## 来歴・再生成

保存データの生成実装commitと全入力hashは[metadata.json](https://github.com/oz-coden/power-sum-equations/blob/main/studies/inference/data/metadata.json)。生成器はhash対象入力が当該commitのblobに一致してから生成する。新しいview/dependency checker、通常証明・補足・37命題review表、形式ソース、固定依存・CIの契約まで束縛範囲を拡張した。

[remediation-before.json](https://github.com/oz-coden/power-sum-equations/blob/main/studies/inference/data/remediation-before.json)は初回監査対象SHAのclean checkoutから得た元反例で、その入力hashを歴史blobへ照合する。[remediation-changes.json](https://github.com/oz-coden/power-sum-equations/blob/main/studies/inference/data/remediation-changes.json)には保存セルの変更前後と理由を、[dependency-impact.json](https://github.com/oz-coden/power-sum-equations/blob/main/studies/inference/data/dependency-impact.json)には影響索引を保存する。保存46セルの数学的個数・可解性・記号は変えず、metadataと来歴を更新する。誤っていたカタログ外の保証を互換性のために残していない。

## 形式検証・未確認事項

T201の多重集合/storage計数、型付きSubject全体、公開checker全体、依存解析を形式証明したわけではない。Leanは旧9＋新7の補助命題だけで、zero_extensionは和保存を示し高さ/gcd属性を表現しない。Z3は旧3モデルのUNSATでありproof traceの別検査はない。

自然言語依存の意味上の完全性、全巨大入力の資源上限、未取得文献箇所・世界探索端点・網羅的新規性比較、一般の区画被覆・再開・停止は未確認。大規模実行の許可をこの自己検証から導かない。

## 自己判定

全工程と最終HEADのCI成功を確認した修正版をREADYとして独立再監査へ提出する。最終の判定とSHAはPRの対応報告を正本とする。Phase 2のmainマージ、Phase 3正式移行、大規模探索は本修正の対象に含めない。
