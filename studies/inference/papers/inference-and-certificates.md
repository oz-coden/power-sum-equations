# 保証の導出と独立検査

## v2局所証明書

[local_v2.py](https://github.com/oz-coden/power-sum-equations/blob/main/src/powersum/local_v2.py)は剰余・gcd・非零flagを全層保存し、[別検査器](https://github.com/oz-coden/power-sum-equations/blob/main/foundation/oracle/local_v2_checker.py)は反復乗算と密配列で再計算する。0剰余でも実基数0と正の法倍数を分ける。0^0=1はsubjectの版に明示する。

外部requestはschema_version=2、subject、modulus。証明書内requestとの型を含む一致を要求する。対象定数が到達上位集合に入らなければ局所障害、入れば必要条件を通過しただけ。原始・非零は状態で追跡するが、相殺なし等は捨てた上位近似であり、通過をその全述語付き集合の存在証明にしない。v1の古い証拠・検査器も版1として保存する。

## 小規模推論証明書

[inference.py](https://github.com/oz-coden/power-sum-equations/blob/main/src/operations/inference.py)は明示した有界の計画を生成し、[独立検査器](https://github.com/oz-coden/power-sum-equations/blob/main/foundation/oracle/inference_checker.py)はpowersumをimportせず、各座標写像と仮定・結論を別に再構成する。型検査と正確な等式検査は[subject_contract.py](https://github.com/oz-coden/power-sum-equations/blob/main/foundation/oracle/subject_contract.py)にある。

証明書はschema_version、kind、nodes、root、generationを持つ。各nodeはid、rule、parents、subject、parameters、claim。claimはexists＋証人、infinite＋代表証人、empty。rootのsubjectを呼出側のexpected_subjectへ束縛する。親は先に検査されたnodeのみ許し、循環・欠落・重複を拒否する。

| 規則群 | 検査する内容 |
|---|---|
| witness | 証人の整数等式、域、零乗、5述語、箱 |
| exchange / pad_zero / common / single / scale | 項数・定数・実座標を再計算。零拡張は正次数・零を許す域 |
| compose / remove_zero / cancel / lower_degree | 親の型を一致させ、逆像条件と式を再検査 |
| scale_infinite | 固定式へ留まる同次または0次、非零の元、無限域、primitive制限なし |
| common_infinite | 無限域、少なくとも1共通項。原始を要求するなら元が原始。相殺なし/分解不能への無条件適用は拒否 |
| local_obstruction | 同じ外部subjectに束縛した局所証明書が障害を証明 |
| empty_by_padding / empty_by_degree / empty_exchange | 単射の対偶、述語の保存、箱上限の向きを検査 |

16規則と19保存例を用意した。複数規則の連鎖、非零定数の原始無限族、有限箱の障害も含む。`bounded_propagation`は最大128個の明示ターゲットへ、種の証人から同一/交換/零拡張を自動適用する限定例。任意の方程式を解く一般推論エンジンではない。証明計画は最大64nodeで、無限なパラメータ空間の飽和処理を行わない。

## 実行と信頼境界

```sh
python pslab.py stage phase-2 --out build/inference-and-certificates
cd build/inference-and-certificates
python -m verification.local_v2_checker request.json certificate.json
python -m verification.inference_checker subject.json derivation.json
python -m verification.check_phase2_artifacts
```

保存例の外枠からrequest/expected_subjectとcertificateを別ファイルへ抽出し、実運用では**自分が検査したいsubjectを外から指定**する。外枠自体に署名認証はない。[condition-v2.schema.json](https://github.com/oz-coden/power-sum-equations/blob/main/foundation/checks/condition-v2.schema.json)は構造検査、各checkerが数学的意味を検査する。

generation.method/implementationは説明用来歴であり、指定コードが実際に実行された履歴・署名を認証しない。別の文字列へ変更しても数学的内容が同じなら受理する。source hashとcommitは版を特定する情報で、計算実行の暗号学的証明ではない。新検査結果はprovenance_authenticated=falseを返す。

独立とはコード経路が別という意味であり、同じ担当者・Pythonランタイム・標準整数演算を共有する。通常証明の正しさ、既知定理の出典、検査器全体の正しさまで形式保証しない。推論証明書も大規模探索の被覆証明書ではない。
