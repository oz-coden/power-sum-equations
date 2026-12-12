# R3-004 — 位数3の加法構造と正確飽和閾値

**研究内自己確認済み・独立確認への提出資料。数学的新規性と優先権は未確定。** 本課題は継続研究R3の個別成果であり、新しい包括的Phaseではない。

素数P≡1 mod3の位数3の非零べき像をR={0,1,z,z²}とする。既知の表示P=a²+ab+b², a>b>0と純和数T=a+b−1を入力に、固定符号和pR−qRの完全飽和境界を通常証明で導出した。

$$pR-qR=\mathbb Z/P\mathbb Z\quad\Longleftrightarrow\quad p+2q\ge T\text{ and }2p+q\ge T.$$

従ってE=ceil(2T/3), U=T, T−E=floor(T/3)。次数と法が変化するこのクラスで節約量は非有界である。既知pure/easy公式を新発見と扱わない。新しい通常証明の独立数学評価・人間査読・一般形式証明は未実施。

- [初学者向け解説](beginner-guide.md)：余りの集合から格子・閾値まで。
- [通常証明5件](mathematics.md)・[局所結果/依存索引](result-registry.json)。
- [実験・成果報告](results.md)・[データ辞書と再現手順](../../datasets/r3-004/README.md)。
- [研究者向け観察案内](researcher-guide.md)・[動作する格子教材](../../analysis/r3-004.html)。
- [原著照合](literature.md)・[局所文献台帳](references.csv)。
- [検証・限界・次課題](verification-report.md)。
- [R3-003正式確定](acceptance-r3-003.md)・[独立評価overlay](evaluation-overlay.json)。
- [生成前計画](plan.json)・[既存17family再集計](prior-core.json)・[発見区画解釈の固定](discovery-freeze.md)。

本研究は局所合同条件の研究である。全剰余への到達は、大域的整数解の存在に対する十分条件ではない。一般Subject/checkerの次数上限64を変更していない。
