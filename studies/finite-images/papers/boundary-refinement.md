# 境界の段階的な再判定

元の572セルはm2/3/4/6、c−5..5、p/q≤3,k≤4,H5、非負ordered、追加述語なしである。`finite-boundaries`のglobal_existence列は、初期段階の証人または選択した法による判定を保存する。後から列を書き換えず、判定更新を別データへ記録した。

| 段階 | 存在 | 非存在 | 研究内未判定 |
|---|---:|---:|---:|
| 初期H5＋指定5法 | 242 | 298 | 32 |
| 符号・小べき差・高さ7/20追試 | 246 | 320 | 6 |
| R008の証人の伝播 | 250 | 320 | 2 |
| 高さ34の証人と左右交換 | 252 | 320 | 0 |

[有限追試record](https://github.com/oz-coden/power-sum-equations/blob/main/archive/evidence/phase4/boundary-followup.json.gz)は4箱592704候補、上限600000候補/60秒、実行約0.46秒。各箱は独立checkerの20万候補以内であり、未知領域の大規模探索ではない。H20でE(3,2,2,4)に4順序付き解がある。例えば7³+10³−2³−11³=4。最小高さ11で、より低い全箱もH20に含まれるため、このSubjectについて高さ11未満の解がないことも保証する（T306）。他の3箱の0件はH20内だけの結果。

T215の符号条件は20セルを除外する。T411により立方差±2は大域で不可解。7³−6³−5³=2は別の保存データから再検査した既知構造の証人である。

R008のIntroductionには、

569936821221962380720³ − 569936821113563493509³ − 472715493453327032³ = 3

という既知の恒等式がある。原文と厳密整数演算で照合した [C118]。負側へ2³を追加すれば定数は3−8=−5となり、E(3,1,3,−5)の存在が従う（T208、C119）。左右交換で定数−3と5の対応する2セルも保証される。これは文献の再利用と伝播であり、新しい数値解の発見ではない。既知27レコードは保持し、この証人は別の判定ファイルに記録する。

[中間判定](https://github.com/oz-coden/power-sum-equations/blob/main/studies/finite-images/data/boundary-refinement.json)と[文献による判定](https://github.com/oz-coden/power-sum-equations/blob/main/studies/finite-images/data/boundary-final-assessment.json)は、元recordID・dataset hash・親データhash・生成source revision・証人・proofIDを保持する。ここまでの未判定2件は 34³−14³−23³−29³=4 と左右交換で解決した。[最小高さの証明](../../cubic-height/papers/mathematics.md)と[更新データ](../../cubic-height/data/boundary-overlay.json)を参照。

再検査：

```sh
python pslab.py check phase-4 --out build/finite-images-check
```

元の仮説発見データと追試、原著論文の既知証人は同じ独立標本ではない。判定の更新履歴として利用する。
