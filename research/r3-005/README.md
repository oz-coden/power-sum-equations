# R3-005 — 衝突後の加法構造と像数単調性

研究内自己確認済み、独立確認への提出資料。新規性・優先権は未確定。新たな独立AI数学評価、人間専門家査読、一般形式証明は未実施。

対象は位数3の像R={0,1,z,z²}。六つの線形不等式による整数領域D(p,q)を核格子で商に取るとき、衝突によって何点分の像が失われるかを研究する。

通常証明P01～P06を記録した。特にk≤a+b−1ではfiberが最大3点であり、辺衝突C₂と基本三角形Fによって

$$|S(p,q)|=|D(p,q)|-C_2+F$$

と正確に数えられる。切断二項係数による交差数式、循環ノルム商の純和数、分解素数冪の位数3像への適用、固定kの単調性を検査する折点縮約も導出した。三つの普遍的な像数仮説は未解決で、有限支持と通常証明の範囲を分ける。

- [初学者向け解説・観察](beginner-guide.md)
- [通常証明](mathematics.md)・[局所結果/依存索引](result-registry.json)・[仮説](hypotheses.json)
- [日本語成果報告](results.md)・[検証と限界](verification-report.md)
- [データ辞書・全データ](../../datasets/r3-005/README.md)
- [原著照合と既知性](literature.md)・[局所文献台帳](references.csv)
- [論文化準備資料（英語）](paper-preparation.md)
- [短い標準Python再現](reproduce.py)・[素数冪の完全frontier](prime-power-frontiers.json)
- [R3-004正式確定](acceptance-r3-004.md)・[評価overlay](evaluation-overlay.json)・[L01追加訂正](correction-L01.md)
- [生成前計画](plan.json)・[校正の改善履歴](calibration-development.json)・[発見解釈固定](discovery-freeze.md)

旧822ファイルと過去の数学資料・証拠はbyte不変。一般Subject/checkerの次数64上限は変更していない。高次数は専用の有限剰余実験で扱う。局所飽和を大域整数可解性の十分条件とは扱わない。
