# Phase 2 独立監査7指摘への修正

> 当時の検査範囲と結果を記録した資料。現在の実行方法は[再現手順](https://github.com/oz-coden/power-sum-equations/blob/main/guides/reproduction.md)を参照。

対象は[PR #3](https://github.com/oz-coden/power-sum-equations/pull/3)。初回対象SHA `15909dcffbc8fdacf714c252369e6d70493896c5`に対する[独立監査](https://github.com/oz-coden/power-sum-equations/pull/3#issuecomment-7506141839)はFAIL（High 4、Medium 2、Low 1）だった。本資料は修正担当者による対応・自己検証記録であり、独立再監査やマージ許可ではない。

## 対応と根本原因

| ID | 修正前に再現した事象 | 修正内容・修正後の受入 |
|---|---|---|
| H01 | 0次非負2対0・H=1000・sideの真値501501に対し1002001を返し、別checkerも受理 | ordered/side/storageごとのT201計数。生成側は重複組合せと非減少代表、検査側は係数の漸化式と交換固定点による計数。501501を返し旧偽レコードは拒否 |
| H02 | 固定pの1分割をall_splits/exists_splitとして出力 | 量化時はn/k/cのみを受け付けp/qの固定・軸指定を拒否。独立view checkerで全k+1分割の一意な被覆、欠落・重複・空members、三値集約を検査 |
| H03 | 補助整数域の平方差・相殺なし・H=1000を空と判定 | T220の有限分岐にも正/非負ガード。小箱は絶対値Hの[-H,H]を完全列挙。大箱は適用定理がなければunknown、upper=null。証人(1;−1)を保持し偽の非存在を返さない |
| H04 | 空→零1項で高さ/gcdがnull→0となるのに、保存と記述 | T205の非空条件と空の例外を本文・証明・台帳・C076・規則表・実装docへ反映。空の定義を変更せず、単射・非零性・箱包含を維持 |
| M01 | T201無効化がT202/C073へ、T206がT210/C081へ伝わらない | 旧16・新21命題の依存を点検しreview表へ記録。16規則の対応と保存セル・図表・証明書の逆引きを追加。全37命題の本文参照・台帳全文を照合 |
| M02 | boolを整数1へ変更、未知field/status、存在しない参照を単体checkerが受理 | 公開checkでschema→厳密型→ID/引用契約→数学的意味→表示/状態の順に検査。外部Subjectの束縛と完全検査CLIを提供。不正入力は拒否 |
| L01 | 高さ60の有限未完了を文献上の未解決と分類 | resource_limitとmethod_inconclusive等を分離。C007に一致する無制限・正域・ordered・追加述語なしに限り、claim_idと参照ID付きopen_problemを付与 |

共通原因は、通常命題の適用条件が照会分岐に十分反映されず、直接列挙できる小箱だけが一部の誤りを隠していたこと、別コード経路も同じ条件漏れを共有していたこと、構造・型検査を単体の公開意味検査へ統合していなかったことにある。修正は反例値だけの分岐ではなく、定義域・商・範囲・述語・空の条件を一般に検査する。

## 横断点検での追加事項

- 旧T108の「高さ/gcdがt倍」にも非空条件が省略されていた。監査済み旧本文は保存し、[現行補足](https://github.com/oz-coden/power-sum-equations/blob/main/foundation/papers/theory/legacy-clarifications.md)と台帳から条件を明示した。空を倍率写像で写してもnullのままであることを回帰検証する。
- 図表の量化ガードに加え、空・重複軸値、不正なfixed値・フィルタ型、対象外セルだけの図表のdomain/quotientも検査する。
- 補助整数域の大域照会は対象外として返すが、旧map checkerは3立方の一部で非負域の必要条件metadataを要求して拒否していた。照会側と検査側の範囲ガードを揃え、1260件の対象外レコードでも完全検査が整合することを追加確認する。
- T109/T116/T209等の参照も点検し、自己完結するv2証明と旧域の関連手法を区別した。T217の非負6次の単元数部分は本文内に証明を追加した。
- 空タプルの有限計数は資源上限0でも数学的に判定できるため、追加述語と空の属性を直接評価する。nullを0へ正規化しない。

## 再現方法

```sh
python -m unittest verification.test_phase1 verification.test_phase2 verification.test_phase2_remediation -v
python verification/reproduce_phase2_findings.py --expect-fixed
python -m verification.check_phase2_artifacts
python -m verification.dependencies T201
python -m verification.dependencies T206
```

`reproduce_phase2_findings.py --repo /path/to/audited-checkout`で元SHAの7事象も再現できる。保存した[remediation-before.json](https://github.com/oz-coden/power-sum-equations/blob/main/studies/inference/data/remediation-before.json)は元のclean checkoutで実行し、対象SHAと選択入力hashを記録した。artifact検査はそのhashを元commitのblobへ照合する。修正後の例と実行環境・全工程は[phase2-report.json](https://github.com/oz-coden/power-sum-equations/blob/main/studies/inference/checks/phase2-report.json)へ記録する。dirty treeの場合はその事実も出力し、HEADだけで異なるコードを認証しない。

## 検証と保証の範囲

旧14、新14、監査対応10のunittest群を実行する。追加検査には0次8640照会（3域・3商・全32述語組合せ）、符号付き対角2304照会、seed固定2000の追加パラメータ、実際の100000候補上限の両側、変更した証明書/レコードの拒否、公開CLIを含む。参照値は反復乗算・真部分集合・明示的な商代表から計算し、比較対象の出力を正解にしない。

これは修正担当者の差分・回帰検証である。別コードであることは誤った前提を共有しない証明ではない。0次の商公式は通常証明であり、Leanで全計数を形式化したものではない。

Lean旧9・新7補題、Z3旧3モデルの範囲は維持する。新Leanのzero_extensionは和の保存であり、空の高さ/gcd属性は表現していない。形式化されていない属性を形式保証済みとしない。Z3のUNSAT proof traceを別検査したとはしない。

## 保存データと依存の変更

46セル・86保証・7断面、19推論・4局所証明書を再生成する。保存済み46セルの個数・可解性・記号は修正により変わらず、open_problemの明示、有限/大域の未判定分類、実装/入力来歴、履歴が更新される。旧Subject/証明書の版と意味は維持し、公開マップの完全検査は新しい必須metadataを要求する。

実装commitと全入力hashは[metadata.json](https://github.com/oz-coden/power-sum-equations/blob/main/studies/inference/data/metadata.json)を正本とする。新しいview/dependency検査、37命題のreview表、16規則の対応、通常証明・補足・形式ソース、固定依存とCI契約も入力hashへ加える。保存時の実装commitと成果物・報告の最終HEADは別であり、両者を混同しない。

依存の影響は[dependency-impact.json](https://github.com/oz-coden/power-sum-equations/blob/main/studies/inference/data/dependency-impact.json)へ保存し、再計算で検査する。初回修正時点では保証claimだけを対象としていたが、再監査でmetadataの漏れが判明した。[残存指摘の修正](dependency-remediation.md)で保証・必要条件・未解決情報・引用へ拡張し、残る正当な保証まで誤りとすることはしない。宣言DAGの非巡回性は、自然言語の依存が完全である証明ではない。

Phase 0/1の保護55ファイル、27既知レコード、48完全箱、元の台帳prefix、旧証明書を維持する。追加文献や未確認の新規性・安全性を確定結果として登録しない。ライセンス・引用方針は従来どおり。

## 今後の研究

現検査器の次数上限64と11〜99次の将来比較を区別し、65〜99は資源・独立検証契約の拡張後とする。大規模な分析環境・探索器を完成したとはしない。

## 再監査への提出条件

本修正の自己判定は、全回帰・追加検査、データ/hash・形式補題、最終HEADのCI成功を確認してREADYとする。独立再監査のPASSではなく、mainマージ、Phase 3正式移行、大規模探索の開始は別の判断を要する。最終HEADとCIの実行URLはPRの対応報告を正本とする。

未確認事項はPython全体の形式検証、自然言語依存の完全性、全巨大入力の資源上限、SMT proof trace、旧文献の未取得箇所・世界探索境界、一般探索の被覆・再開・停止である。
