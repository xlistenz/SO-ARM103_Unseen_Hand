# SO-ARM103 · Unseen Hand ｜遠隔操作用の一対のロボットアーム

[English](../en/README.md) · [繁體中文](../zh-TW/README.md) · [हिन्दी](../hi/README.md) · [Español](../es/README.md) · [Français](../fr/README.md) · [العربية](../ar/README.md) · [বাংলা](../bn/README.md) · [Русский](../ru/README.md) · [Português](../pt/README.md) · [Bahasa Indonesia](../id/README.md) · **日本語**

> **[v0.2.1 · L10 / F10](../../print/v0.2.1/README.md)**　両方の旋回台で中央のリブを下側の横桟につなぎました。v0.2.0 のアーカイブを使う場合は、印刷前に 01 と 03 を差し替えてください。他の部品が印刷済みなら、L10 と F10 だけを再印刷できます。
>
> [01 紫](../../print/v0.2.1/01_Leader_Purple_X1C_PETG_04_UH02H.3mf) · [03 オレンジ](../../print/v0.2.1/03_Follower_Orange_X1C_PETG_04_UH02H.3mf) · [L10](../../print/v0.2.1/reprint/L10_Leader_Purple_X1C_PETG.3mf) · [F10](../../print/v0.2.1/reprint/F10_Follower_Orange_X1C_PETG.3mf)

[組み立てと検証](BUILD.md) · [部品カタログ](PARTS.md) · [対話式チェックリスト](../../print/v0.2.1/Checklist.html#ja) · [図解マニュアル](../../engineering/Guide_zh-TW.pdf)

**UH02H ・ 配色 J ・ デジタル試作版**

[組み立てと検証の手引き](BUILD.md) ・ [部品表](../../engineering/01_inputs/BOM.csv) ・ [色別の印刷プロジェクト](../../engineering/05_bambu/colors/)

![正面 · SO-ARM103 · UH02H J](../../engineering/06_design/colors/J_cover.png)

紫と緑のリーダーには操作用のグリップが、オレンジと赤のフォロワーには平行グリッパーが付いています。　[**画像集 · 18 PNG**](GALLERY.md)

Unseen Hand は、卓上で使う操作側と作業側のロボットアームを一組にしたものです。操作側のリーダー（L）のグリップを動かすと作業側のフォロワー（F）がその動きをなぞり、指で引くレバーの位置に応じて平行グリッパーが開閉するよう設計しました。左右の爪は同じ距離だけ逆方向に動くため、開口の中心は一定です。

[SO-101](https://github.com/TheRobotStudio/SO-ARM100) の関節構成とサーボの取り付け方式を生かし、[SO-ARM 102](https://github.com/roboninecom/SO-ARM102) の平行グリッパーをベースに、既存の手首と手持ちの部品に合うよう再設計しました。ここで公開するのは機構の設計、製作用データ、オフラインで動くシミュレーターです。実機の制御環境の構築とキャリブレーションは別途必要です。

> **製作前にご確認ください。** 検証はデジタル上で行いました。実機での造形精度、爪や留め具の耐久性、100 g の把持性能は未確認です。最大まで伸ばした姿勢は無負荷でも定格トルクを超える計算です。リーダー側の電源仕様も確認が済むまで通電しないでください。

**[製作用パッケージ · 141 MB · v0.2.0](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/UnseenHand_J_Workshop.zip)**　·　[技術資料一式 · 738 MB · v0.2.0](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/UnseenHand_UH02H_J_Full.zip)　·　[チェックサム](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/SHA256SUMS.txt)

[00 · はめあい試験片](../../engineering/05_bambu/colors/Trials/00_Calibration_X1C_PETG_04_UH02H.3mf)　·　[A4 · PDF](../../workshop/FieldCard_zh-TW.pdf)　·　[3D · HTML](../../workshop/Service.html)

## 目的別の使い方

1. **印刷する**　製作用パッケージをフォルダーごと展開し、`J_Print/START.html` を開きます。プレートごとの配置と必要なフィラメント量を確認し、まず 00 の試験片を印刷します。はめあいが適切なら、01～04 の各プロジェクトを一度ずつ印刷してください。比較用の旧配色にも同じ部品が含まれています。
2. **部品を探す**　WebGL 2 対応のブラウザーで [J 版の部品ビューアー](../../workshop/Service.html) を開き、右上のボタンから部品番号を検索します。取り付け位置やカバーの外し方を確認できます。チェック結果は閉じる前に JSON に書き出し、次回はマージして再開します。[両面の作業カード](../../workshop/FieldCard_zh-TW.pdf) のチェック欄とは連動しません。
3. **設計を変更する**　リポジトリの `engineering/` または技術資料一式の `v02/` を使います。ローカルの [スタートページ](../../engineering/START.html) から各ツールに移動できます。[部品ごとの STEP](../../engineering/04_cad/STEP/) で取り合いを確認し、形状を変えるには [ソースコード](../../engineering/src/) を参照してください。[グリッパー単体のモデル](../../engineering/04_cad/UH02H_ParallelTool.step) はフォロワーの部分組立図です。

技術資料の原本と画面表示は繁体字中国語です。英数字の部品番号は各言語で共通です。たとえば `F52` はフォロワーの手首にあるカメラ用配線の出口カバーで、赤の第 1 プレートに入っています。組立図が旧配色の場合も番号で照合してください。GitHub のコード表示では 3D ビューアーを実行できないため、ダウンロードして開きます。

## PETG の色分けと印刷見積もり

| Bambu Studio | 主な部品 | 点数 | プレート数 | 材料 | 時間 |
|---|---|---:|---:|---:|---:|
| [01 紫](../../print/v0.2.1/01_Leader_Purple_X1C_PETG_04_UH02H.3mf) | L のフレーム、グリップ基部、レバー | 11 | 2 | 442.50 g | 44 時間 08 分 |
| [02 緑](../../print/v0.2.1/02_Leader_Green_X1C_PETG_04_UH02H.3mf) | グリップ L51、配線カバー | 9 | 2 | 61.55 g | 7 時間 16 分 |
| [03 オレンジ](../../print/v0.2.1/03_Follower_Orange_X1C_PETG_04_UH02H.3mf) | F のフレーム、グリッパー支持部、駆動部 | 18 | 4 | 465.86 g | 47 時間 38 分 |
| [04 赤](../../print/v0.2.1/04_Follower_Red_X1C_PETG_04_UH02H.3mf) | 左右の爪 F62L/R、配線カバー | 18 | 2 | 74.72 g | 13 時間 11 分 |

合計 **56 点、10 プレート、1,044.63 g、112 時間 12 分**。サポートとブリムを含むスライス結果です。試験片、治具、再印刷分は含みません。各プロジェクトは単色なので、AMS がなくても造形できます。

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
