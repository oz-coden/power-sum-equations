# Phase 3：探索最適化と実験数学

目的は可解性の研究を進めるため、完全な有限探索、厳密な構造化データ、人間の対話的観察、仮説の反証・説明を結び付けること。個別の未知解発見や性能記録を完了条件としない。

- [Phase 2確定](acceptance-phase2.md)：監査済みtreeとmain merge、N-L02修正。
- [探索仕様・費用](search-algorithms.md)、[通常証明T301–T307](../theory/phase3-propositions.md)、[被覆・再開](coverage-and-restart.md)。
- [データ辞書](data-dictionary.md)、[実際の結果](results.md)、[ローカル分析画面](../../analysis/README.md)。
- [仮説・観察・反例](hypotheses-and-observations.md)、[順逆計算量・暗号への長期接続](complexity-and-cryptography.md)。
- [検証報告](verification-report.md)、[制約と次のゲート](limitations-and-roadmap.md)。

研究対象はE(m,p,q,c)、次数mと項数k=p+qを独立に扱う。コードのnはmと同じ。非負基数を主対象、0^0=1、空和0。正域・補助整数域、ordered/side/storage、追加5述語の契約を維持する。数学的定義と有限の実装上限を区別する。

実行例：

```sh
python - <<'PY'
import json
from powersum import Equation, Subject
open('/tmp/subject.json','w').write(json.dumps(Subject(Equation(2,2,1,0),5).to_dict()))
PY
python -m powersum.search_cli /tmp/subject.json --algorithm mitm_hash --output /tmp/result.json
python -m powersum.search_cli /tmp/subject.json --checkpoint /tmp/checkpoint.json --output /tmp/run.json
python analysis/serve.py
```

正式生成と統合検証はcommit済みソース、固定依存とLean 4.19.0を使う。[検証報告](verification-report.md)の手順を参照。Phase 3の判定は実装担当者による自己検証であり、独立監査を待つ。新規の数学的優先権、暗号学的安全性、大規模探索の実行許可は主張しない。
