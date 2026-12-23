# SO-ARM103 · Unseen Hand ｜遠隔操作用の一対のロボットアーム

[English](../en/README.md) · [繁體中文](../zh-TW/README.md) · [हिन्दी](../hi/README.md) · [Español](../es/README.md) · [Français](../fr/README.md) · [العربية](../ar/README.md) · [বাংলা](../bn/README.md) · [Русский](../ru/README.md) · [Português](../pt/README.md) · [Bahasa Indonesia](../id/README.md) · **日本語**

**3D 組み立てと配線** · [リーダーアーム · 全21手順](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=ja#L/prep) · [フォロワーアーム · 全32手順](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=ja#F/prep) · [カメラの配線](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=ja#F/camroute)

> **[v0.2.2 · F50I · B201](README.md#f50i)**　**03 は v0.2.2**、01・02・04 は v0.2.1 を使用します。オレンジの新しいセットには、旧図面の F50 に代わる F50I が 1 個入っています。旧版を印刷済みの場合は F50I だけを追加印刷してください。旧型のモータークリップは不要です。
>
> [v0.2.1 · L10 / F10](../../print/v0.2.1/README.md) · [01 紫](../../print/v0.2.1/01_Leader_Purple_X1C_PETG_04_UH02H.3mf) · [03 オレンジ](../../print/v0.2.2/03_Follower_Orange_X1C_PETG_04_UH02H.3mf) · [L10](../../print/v0.2.1/reprint/L10_Leader_Purple_X1C_PETG.3mf) · [F10](../../print/v0.2.1/reprint/F10_Follower_Orange_X1C_PETG.3mf)

[組み立てと検証](BUILD.md) · [部品カタログ](PARTS.md) · [対話式チェックリスト](../../print/v0.2.2/Checklist.html#ja) · [図解マニュアル](../../engineering/Guide_zh-TW.pdf)

<a id="f50i"></a>

## F50I · B201 カメラマウント一体型グリッパーベース

[プロジェクトページ](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/?lang=ja) · [F50I の穴間隔を確認](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/f50i/START.html?lang=ja#checker) · [3D で着脱を確認](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/f50i/F50_B201_3D.html?lang=ja#service) · [組立ガイド（繁体字中国語）](../f50i/F50_B201_Guide_zh-Hant.pdf)

**[オレンジ一式 · 03](../../print/v0.2.2/03_Follower_Orange_X1C_PETG_04_UH02H.3mf)** · [F50I 単品](../f50i/print/F50I_Orange_B201_X1C_PETG.3mf) · [原寸確認シート · 1:1](../f50i/F50I_Fit_1to1.pdf) · [試し合わせ用部品（任意）](../f50i/optional_fit/TEST_ONLY_B201_M2p5.3mf)

| ![B201 カメラマウント一体型グリッパーベース](../f50i/images/hero_1800.png) | ![B201 · M2.5 × 9 mm](../f50i/images/standoffs_1600.png) |
|---|---|

B201（IMX291）の基板は 38 × 38 × 1.5 mm です。内側の穴の中心間距離を縦横ともに測り、一辺 27.8～29.2 mm の正方形になっていることを確認します。図の 28 mm は写真からの推定値で、実機では未確認です。

1. 電源と USB を抜き、F50I を J5 に固定して F6 と F61 を取り付けます。鏡筒との干渉を避けるため、**F60 を先に取り付け、カメラは後から装着します**。
2. 作業台でレンズを手前に向け、内側の左上と右下の穴に正面から M2.5 × 5 mm のねじを通します。裏側に両端がめねじの真鍮スペーサー（M2.5 × 9 mm）を 2 本固定します。ねじは前後で計 4 本使います。
3. スペーサーの先端を斜面から約 2 mm 浮かせたまま下へ滑らせ、長穴に合わせて密着させます。背面から残りのねじ 2 本で固定します。プラグの隙間を確認し、USB ケーブルを中央の窓から F52 に通し、手首にたるみを残します。

**UH02H ・ 配色 J ・ デジタル試作版**

[組み立てと検証の手引き](BUILD.md) ・ [部品表](../../engineering/01_inputs/BOM.csv) ・ [色別の印刷プロジェクト](../../engineering/05_bambu/colors/)

![正面 · SO-ARM103 · UH02H J](../../engineering/06_design/colors/J_cover.png)

紫と緑のリーダーには操作用のグリップが、オレンジと赤のフォロワーには平行グリッパーが付いています。　[**画像集 · 18 PNG**](GALLERY.md)

Unseen Hand は、卓上で使う操作側と作業側のロボットアームを一組にしたものです。操作側のリーダー（L）のグリップを動かすと作業側のフォロワー（F）がその動きをなぞり、指で引くレバーの位置に応じて平行グリッパーが開閉するよう設計しました。左右の爪は同じ距離だけ逆方向に動くため、開口の中心は一定です。

[SO-101](https://github.com/TheRobotStudio/SO-ARM100) の関節構成とサーボの取り付け方式を生かし、[SO-ARM 102](https://github.com/roboninecom/SO-ARM102) の平行グリッパーをベースに、既存の手首と手持ちの部品に合うよう再設計しました。ここで公開するのは機構の設計、製作用データ、オフラインで動くシミュレーターです。実機の制御環境の構築とキャリブレーションは別途必要です。

> **製作前にご確認ください。** 検証はデジタル上で行いました。実機での造形精度、爪や留め具の耐久性、100 g の把持性能は未確認です。最大まで伸ばした姿勢は無負荷でも定格トルクを超える計算です。リーダー側の電源仕様も確認が済むまで通電しないでください。

**[製作用パッケージ · 141 MB · v0.2.0](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/UnseenHand_J_Workshop.zip)**　·　[技術資料一式 · 738 MB · v0.2.0](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/UnseenHand_UH02H_J_Full.zip)　·　[チェックサム](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/SHA256SUMS.txt)

> v0.2.0 のアーカイブには旧版の 01 と 03 が入っています。印刷には上記リンクの更新版を使用してください。

[00 · はめあい試験片](../../engineering/05_bambu/colors/Trials/00_Calibration_X1C_PETG_04_UH02H.3mf)　·　[A4 · PDF](../../workshop/FieldCard_zh-TW.pdf)　·　[3D · v0.2.2](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/Service.html#F50I)

## 目的別の使い方

1. **印刷する**　製作用パッケージをフォルダーごと展開し、`J_Print/START.html` を開きます。プレートごとの配置と必要なフィラメント量を確認し、まず 00 の試験片を印刷します。はめあいが適切なら、01～04 の各プロジェクトを一度ずつ印刷してください。
2. **部品を探す**　WebGL 2 対応のブラウザーで [J 版の部品ビューアー](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/Service.html) を開き、右上のボタンから部品番号を検索します。取り付け位置やカバーの外し方を確認できます。チェック結果は閉じる前に JSON に書き出し、次回はマージして再開します。[両面の作業カード](../../workshop/FieldCard_zh-TW.pdf) のチェック欄とは連動しません。
3. **設計を変更する**　リポジトリの `engineering/` または技術資料一式の `v02/` を使います。ローカルの [スタートページ](../../engineering/START.html) から各ツールに移動できます。[部品ごとの STEP](../../engineering/04_cad/STEP/) で取り合いを確認し、形状を変えるには [ソースコード](../../engineering/src/) を参照してください。[グリッパー単体のモデル](../f50i/reference/SO103_F50I_Gripper_40mm.step) はフォロワーの部分組立図です。

技術資料の原本と画面表示は繁体字中国語です。英数字の部品番号は各言語で共通です。たとえば `F52` はフォロワーの手首にあるカメラ用配線の出口カバーで、赤の第 1 プレートに入っています。組立図が旧配色の場合も番号で照合してください。GitHub のコード表示では 3D ビューアーを実行できないため、ダウンロードして開きます。

## PETG の色分けと印刷見積もり

| Bambu Studio | 主な部品 | 点数 | プレート数 | 材料 | 時間 |
|---|---|---:|---:|---:|---:|
| [01 紫](../../print/v0.2.1/01_Leader_Purple_X1C_PETG_04_UH02H.3mf) | L のフレーム、グリップ基部、レバー | 11 | 2 | 442.50 g | 44 時間 08 分 |
| [02 緑](../../print/v0.2.1/02_Leader_Green_X1C_PETG_04_UH02H.3mf) | グリップ L51、配線カバー | 9 | 2 | 61.55 g | 7 時間 16 分 |
| [03 オレンジ](../../print/v0.2.2/03_Follower_Orange_X1C_PETG_04_UH02H.3mf) | F のフレーム、グリッパー支持部、駆動部 · F50I | 18 | 4 | 469.53 g | 48 時間 41 分 |
| [04 赤](../../print/v0.2.1/04_Follower_Red_X1C_PETG_04_UH02H.3mf) | 左右の爪 F62L/R、配線カバー | 18 | 2 | 74.72 g | 13 時間 11 分 |

合計 **56 点、10 プレート、1,048.30 g、113 時間 15 分**。サポートとブリムを含むスライス結果です。試験片、治具、再印刷分は含みません。各プロジェクトは単色なので、AMS がなくても造形できます。

## 枝分かれしたフレームと内部配線

三次元のトポロジー最適化を 16 ケース、合計 2,234 回の反復計算で行い、荷重に応じた材料分布を求めました。接触面、取り付け穴、軸受座、配線スペースを確保しながら、枝の合流部に丸みを持たせて造形可能なソリッドに再構成しました。[材料分布の計算結果](../../engineering/06_design/Topology.html) と [設計図集](../../engineering/06_design/Studio.html) を比較できます。

配線カバーは左右の機体にサーボ用が各 8 枚、フォロワーのカメラ用予備経路に 8 枚、合計 24 枚です。短いカバーと比べ、840 組の画像でケーブルが見える投影面積はサーボ用だけで約 44.1%、カメラ用を含めると約 40.9% 減少しました。[姿勢ごとの比較](../../engineering/06_design/conceal/paths.html) で評価したのは見える面積です。関節のそばには動きを妨げないようにたるみを残しています。

## 機構と動作

CAD モデルと動作シミュレーションによる図です。実機の把持力と可搬質量は未測定です。

| ![前腕 L30 の枝分かれ構造](../images/j/02_Branch_frame.png) | ![着脱式の緑の配線カバー](../images/j/04_Cable_covers.png) |
|---|---|
| **前腕 L30 の枝分かれ構造**  <br>開口部に沿って分かれたリブが、両端の関節の取り付け部で再び合流します。 | **着脱式の緑の配線カバー**  <br>カバーを外すとサーボ配線を点検できます。関節の回転に合わせて動けるよう、配線にたるみを持たせています。 |
| ![平行グリッパーの分解図](../images/j/06_Parallel_gripper.png) | ![試験片 B1 の把持シミュレーション](../images/j/07_Grip_simulation.png) |
| **平行グリッパーの分解図**  <br>ピニオン F61 が 2 本のラックを逆方向に動かします。左右の爪は共通の 2 本のシャフトに沿って動きます。 | **試験片 B1 の把持シミュレーション**  <br>幅 40 mm の方向から左右の爪が同じ距離だけ閉じるので、開口の中心は動きません。 |
| ![追従動作のシミュレーション](../images/j/01_Teleoperation.png) | ![低い障害物を越える搬送シミュレーション](../images/j/08_Transfer_simulation.png) |
| **追従動作のシミュレーション**  <br>紫のリーダーの姿勢に合わせて、オレンジのフォロワーが青いブロックをつかみます。 | **低い障害物を越える搬送シミュレーション**  <br>一辺 75 mm の立方体を使い、搬送中の底面と障害物とのすき間を確認できます。 |

[画像集 · 18 PNG](GALLERY.md)

[動作シミュレーション](../../engineering/UnseenHand.html) と [荷重解析](../../engineering/Engineering.html) で試験姿勢を検討できます。再配布時は [ライセンスの適用範囲](../../LICENSING.md) を確認し、[出典と改変履歴](../../engineering/NOTICE.md) を保持してください。

[組み立てと検証](BUILD.md) · [部品カタログ](PARTS.md) · [Engineering](../../docs/ENGINEERING.md) · [GitHub Releases](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases) · [LICENSE](../../LICENSING.md)
