# 原著・記号・既知性の照合

Cipra–Cochrane–Pinner, *Heilbronn's conjecture on Waring's number (mod p)* の著者PDF（https://www.math.ksu.edu/~cochrane/research/heilbronn.pdf）を取得し、Theorem2(a)、§4の定義・格子基底・証明を確認した。a>b>0、P=a²+ab+b²、t=3が非零像の位数3を表す。本研究の次数mに対しt=(P−1)/gcd(m,P−1)。純和数γはT、目標ごとに符号を選ぶδはeasy数であり固定分割Eとは別。原著の根R=a b⁻¹をzと記す。

原著の純和T=a+b−1、easy δ=floor((2a+b)/3)を既知結果KR01として使用する。核基底(a,−b),(b,a+b)は同原著と一致。新しい固定分割frontierの通常証明案は、整数分解と整数cosetの最小Q代表を使う。既知の純和・easy公式や格子基底を新発見とは扱わない。固定符号frontierの既報の有無と新規性・優先権は未確定。

Cochrane–Pinnerの負1変換、Alnaser–Cochraneの純和・easyの量化の相違はR3-003の局所文献補遺を引き継ぐ。Alnaser–Cochrane取得版式(2)の範囲照合は未確定の版固有事項として維持し、出版版の誤りや訂正優先権を断定しない。Subocz/Small原著未取得の状態も引き継ぐ。原PDFの再配布条件は未確認のため同梱しない。

## 書誌・版の記録（2026-12-12 JST）

著者の[出版一覧](https://www.math.ksu.edu/~cochrane/research/research09.html)のWaring項2が、J. Number Theory125(2007), no.2,289–297を確認する。著者公開9頁PDFのSHA256は`b8be670851d7afacc84f2f03341181bcd8fa164cbaf87590822d586c6182cc06`。PDF metadataの作成/更新は2009-09-06 UTCで、掲載年とは別の版情報として記録する。DOI `10.1016/j.jnt.2006.12.001`は書誌引用で確認し、今回出版社版全文は取得していない。著者表記はJ. A. Cipra, T. Cochrane, C. Pinnerを用いる。

Theorem2(a)はPDF p4、位数3の格子証明は§4（PDF p5以降）。本文の根の記号に付いた逆元表示を画像でも確認した。a·bではなくa·b⁻¹であり、この違いは核基底の検査に直結する。純和/易しい表現の量化を定義から照合した。著者PDFの幾何的議論を、本研究の固定符号領域と整数代表に対して拡張した通常証明として記録する。

P05の整数点数にはPickの標準公式を使う。[TU Wienの数学講義資料](https://www.geometrie.tuwien.ac.at/rath/lva/gmu/gmu05_05.pdf)§21で公式と証明を確認した。Pick1899原著scanの取得は失敗しており、原著全文確認とはしない。一般命題の根拠は明示した標準定理と本研究の領域構成である。

## 追加検索と残る既知性調査

検索は位数3/固定符号Waring/frontier、Eisenstein lattice coverage、Cipra–Cochrane–Pinner、sum/difference subgroupを中心に実施。Cochraneの著者資料・出版一覧と既存R3-003補遺を優先した。今回得た原著に固定p,qの必要十分条件が明示されているとは確認できていないが、これを未報告・世界初の証拠とはしない。和差の固定符号、整数格子の被覆、Eisenstein–Jacobi型グラフ等の関連研究を引き続き照合する。原PDFは再配布しない。

|本研究の結果|既知部分との関係|
|---|---|
|P01 整数領域|本稿の構成的整理。一般の整数多面体理論との重複は未評価|
|P02 六角形被覆|既知核格子を利用した通常導出。格子幾何の既知部分を含む|
|P03 固定符号frontier|既知純和公式を入力。easy公式とは異なる量化|
|P04 gap非有界|P03と既知の素数無限性からの導出|
|P05 衝突前個数|格子最短値とPick公式の適用。既知性未確定|
