# SO-ARM103 · 画像集 · J

[English](../en/GALLERY.md) · [繁體中文](../zh-TW/GALLERY.md) · [हिन्दी](../hi/GALLERY.md) · [Español](../es/GALLERY.md) · [Français](../fr/GALLERY.md) · [العربية](../ar/GALLERY.md) · [বাংলা](../bn/GALLERY.md) · [Русский](../ru/GALLERY.md) · [Português](../pt/GALLERY.md) · [Bahasa Indonesia](../id/GALLERY.md) · **日本語**

[概要](README.md)　·　18 PNG · [F50I · B201 カメラマウント一体型グリッパーベース](README.md#f50i)　·　UH02H

CAD モデルと動作シミュレーションによる図です。実機の把持力と可搬質量は未測定です。

![2 台のアームの正面図](../../engineering/06_design/colors/J_cover.png)

紫と緑のリーダーには操作用のグリップが、オレンジと赤のフォロワーには平行グリッパーが付いています。

## 2 台のアーム

| ![上から見たアームの配置](../../engineering/06_design/colors/J_high.png) | ![背面から見た関節付近の配線のたるみ](../../engineering/06_design/colors/J_back.png) |
|---|---|
| **上から見たアームの配置** | **背面から見た関節付近の配線のたるみ** |
| ![操作用グリップを備えたリーダー](../../engineering/06_design/colors/J_L0.png) | ![平行グリッパーを備えたフォロワー](../../engineering/06_design/colors/J_F0.png) |
| **操作用グリップを備えたリーダー** | **平行グリッパーを備えたフォロワー** |
| ![反対側から見たリーダー](../../engineering/06_design/colors/J_L1.png) | ![反対側から見たフォロワー](../../engineering/06_design/colors/J_F1.png) |
| **反対側から見たリーダー** | **反対側から見たフォロワー** |
| ![リーダーとグリップの分解図](../images/j/03_Leader_exploded.png) | ![フォロワーと手首の分解図](../images/j/05_Follower_exploded.png) |
| **リーダーとグリップの分解図** | **フォロワーと手首の分解図** |

## フレーム、配線、操作部

| ![前腕 L30 の枝分かれ構造](../images/j/02_Branch_frame.png) | ![着脱式の緑の配線カバー](../images/j/04_Cable_covers.png) |
|---|---|
| **前腕 L30 の枝分かれ構造**  <br>開口部に沿って分かれたリブが、両端の関節の取り付け部で再び合流します。 | **着脱式の緑の配線カバー**  <br>カバーを外すとサーボ配線を点検できます。関節の回転に合わせて動けるよう、配線にたるみを持たせています。 |

| ![緑のグリップ L51 と紫のレバー L60](../../engineering/06_design/colors/J_G1.png) | ![下から見たグリッパーと 2 本のガイドシャフト](../../engineering/06_design/colors/J_J1.png) | ![正面から見た左右の爪 F62L と F62R](../../engineering/06_design/colors/J_J2.png) |
|---|---|---|
| **緑のグリップ L51 と紫のレバー L60** | **下から見たグリッパーと 2 本のガイドシャフト** | **正面から見た左右の爪 F62L と F62R** |

## グリッパーと動作シミュレーション

| ![平行グリッパーの分解図](../images/j/06_Parallel_gripper.png) | ![試験片 B1 の把持シミュレーション](../images/j/07_Grip_simulation.png) |
|---|---|
| **平行グリッパーの分解図**  <br>ピニオン F61 が 2 本のラックを逆方向に動かします。左右の爪は共通の 2 本のシャフトに沿って動きます。 | **試験片 B1 の把持シミュレーション**  <br>幅 40 mm の方向から左右の爪が同じ距離だけ閉じるので、開口の中心は動きません。 |
| ![追従動作のシミュレーション](../images/j/01_Teleoperation.png) | ![低い障害物を越える搬送シミュレーション](../images/j/08_Transfer_simulation.png) |
| **追従動作のシミュレーション**  <br>紫のリーダーの姿勢に合わせて、オレンジのフォロワーが青いブロックをつかみます。 | **低い障害物を越える搬送シミュレーション**  <br>一辺 75 mm の立方体を使い、搬送中の底面と障害物とのすき間を確認できます。 |

[概要](README.md)
