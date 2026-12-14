# 三次方程式の解と最小高さの検証データ

`manifest.json`は正式ソースcommit、11source hash、入力hash、旧保証親hashと3artifactのbytes/hashを束縛する。`finite-verification.json`に[ChatGPTによる計算機探索で得た検証用入力](../papers/knownness-and-next-work.md)、属性、3経路、計時・Python追跡heap、有限/大域保証を保存する。`solutions.json`はH34全6ordered解、side/storage代表、交換後の全解。`boundary-overlay.json`は2セルだけの疎な更新、2根拠、過去版と現在版の集計。

基数、定数、任意精度の解数・高さは十進文字列。次数・項数・小さな資源counterはJSON整数。タイミングは近似実測値。nullの大域上界を0にしない。Subjectのfalse追加述語は「制約なし」であり、証人の属性がfalseという意味ではない。

境界表の各条件と更新方法は[判定の更新](../papers/boundary-update.md)を参照。

再生成：`python pslab.py experiment r4-001 --out build/cubic`。独立検査：`python pslab.py check r4-001 --out build/cubic-check`。[研究資料](../papers/README.md)。
