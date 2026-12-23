# SO-ARM103 · Unseen Hand ｜組み立てと検証の手引き

[English](../en/BUILD.md) · [繁體中文](../zh-TW/BUILD.md) · [हिन्दी](../hi/BUILD.md) · [Español](../es/BUILD.md) · [Français](../fr/BUILD.md) · [العربية](../ar/BUILD.md) · [বাংলা](../bn/BUILD.md) · [Русский](../ru/BUILD.md) · [Português](../pt/BUILD.md) · [Bahasa Indonesia](../id/BUILD.md) · **日本語**

**3D 組み立てと配線** · [リーダーアーム · 全21手順](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=ja#L/prep) · [フォロワーアーム · 全32手順](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=ja#F/prep) · [カメラの配線](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=ja#F/camroute)

> **[v0.2.2 · F50I · B201](README.md#f50i)**　**03 は v0.2.2**、01・02・04 は v0.2.1 を使用します。オレンジの新しいセットには、旧図面の F50 に代わる F50I が 1 個入っています。旧版を印刷済みの場合は F50I だけを追加印刷してください。旧型のモータークリップは不要です。
>
> [v0.2.1 · L10 / F10](../../print/v0.2.1/README.md) · [01 紫](../../print/v0.2.1/01_Leader_Purple_X1C_PETG_04_UH02H.3mf) · [03 オレンジ](../../print/v0.2.2/03_Follower_Orange_X1C_PETG_04_UH02H.3mf) · [L10](../../print/v0.2.1/reprint/L10_Leader_Purple_X1C_PETG.3mf) · [F10](../../print/v0.2.1/reprint/F10_Follower_Orange_X1C_PETG.3mf)

[概要](README.md) · [部品カタログ](PARTS.md) · [対話式チェックリスト](../../print/v0.2.2/Checklist.html#ja) · [図解マニュアル](../../engineering/Guide_zh-TW.pdf)

## F50I · [B201 カメラマウント一体型グリッパーベース](README.md#f50i)

電源と USB を抜き、F50I を J5 に固定して F6 と F61 を取り付けます。鏡筒との干渉を避けるため、**F60 を先に取り付け、カメラは後から装着します**。

手首を J4 から外し、J5 と F6 を未接続のまま、+X 側から F6 を差し込みます。背面の PA2 × 6 ねじは 41、48 の順に取り付け、続いて F40 の作業穴から 47、46 を締めます。手首を閉じる前に J5 を接続してください。

[プロジェクトページ](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/?lang=ja) · [F50I の穴間隔を確認](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/f50i/START.html?lang=ja#checker) · [3D で着脱を確認](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/f50i/F50_B201_3D.html?lang=ja#service) · [組立ガイド（繁体字中国語）](../f50i/F50_B201_Guide_zh-Hant.pdf)

[プロジェクト概要](README.md) ・ [図解マニュアル](../../engineering/Guide_zh-TW.pdf) ・ [測定記録](../../engineering/Fit_Check.html)

UH02H、配色 J 用の手引きです。繁体字中国語の原本では、7～10 ページに色とプレートの対応表、45～67 ページに配線とカバーの手順、104～105 ページに再スライスとトルクの検証結果があります。[印刷一覧](../../print/v0.2.2/checks/parts.csv) の英数字で部品を探してください。原寸図は拡大縮小せず 100% で印刷し、基準寸法を測ってから使います。

**[製作用パッケージ · 141 MB · v0.2.0](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/UnseenHand_J_Workshop.zip)**　·　[技術資料一式 · 738 MB · v0.2.0](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/UnseenHand_UH02H_J_Full.zip)　·　[チェックサム](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/SHA256SUMS.txt)

> v0.2.0 のアーカイブには旧版の 01 と 03 が入っています。印刷には上記リンクの更新版を使用してください。

[00 · はめあい試験片](../../engineering/05_bambu/colors/Trials/00_Calibration_X1C_PETG_04_UH02H.3mf)　·　[A4 · PDF](../../workshop/FieldCard_zh-TW.pdf)　·　[3D · HTML](../../workshop/Service.html)

## 1. キットの内容と電源を確認する

[SO-ARM101 Pro Kit](https://robotkingdom.com.tw/product/so-arm101-ai-arm-kit-pro-3d/) 1 セットで 2 台を製作する想定です。キットの型名が同じでも、実際の同梱品と [部品表](../../engineering/01_inputs/BOM.csv) を照合してください。

| 使用箇所 | 必要な部品 |
|---|---|
| L1、L3 | STS3215-C044 × 2 |
| L2 | C001 × 1 |
| L4～L6 | C046 × 3 |
| F1～F6 | C018 × 6 |
| 2 台分 | XIAO 制御基板 2 枚、各基板に DC 線と USB-C 線各 1 本、卓上クランプ 4 個、3 芯バスケーブル 12 本 |
| 関節・締結 | 駆動ホーン 12 枚、J1～J4 の反対側の従動ディスク 8 枚、M3 × 6 ねじ 90 本、PA2 × 6 タッピングねじ 60 本 |
| F 専用の追加部品 | Ø6 × 125 mm の丸シャフト 2 本、6 × 10 × 3 mm のフランジ付き軸受 MF106 2 個 |

**作業中は電源と USB を外します。** 販売ページには 7.4 V のリーダー用サーボと 5 V の電源が併記されています。[C001 のメーカー仕様](https://ftservo.github.io/ftservo-wiki/products/models/st-3215-c001/main/) は 6～7.4 V です。基板、サーボ、電源の型式、電圧、極性、接続方法を確認し、販売元から適合の確認が取れるまで通電しないでください。フォロワー用の 12 V 電源をリーダーに接続しないでください。

## 2. はめあいの試験と印刷

Bambu Studio で [00 試験片](../../engineering/05_bambu/colors/Trials/00_Calibration_X1C_PETG_04_UH02H.3mf) をプロジェクトとして開きます。基準は X1 Carbon、0.4 mm ノズル、テクスチャード PEI プレート、Generic PETG です。ノズル 255 °C、プレート 70 °C、初層 0.20 mm、流量比 0.95、最大体積速度 10 mm³/s を出発点に、使用するフィラメントと校正結果に合わせます。[保存済みの設定](../../engineering/05_bambu/saved_parameters.json) も確認してください。

- 00A ではめあい、00B で駆動部、00C で細い枝を確認します。全 3 プレート、28 点で 97.78 g、14 時間 53 分の見積もりです。スプールを替えたら該当箇所の試験を繰り返します。
- 冷めてからサポートを除去し、Q05 のシャフト保持爪に白化がないか確認します。Q06、Q07、Q10 では軸受の座面と回転を調べます。フランジの外径 11.2 mm、厚さ 0.60 mm は仮定値です。実物を測ってください。
- 標準 H の留め爪の突き出しは片側 0.21 mm です。清掃後も Q12 と Q13 がきつい場合は、[はめあい調整用プロジェクト](../../engineering/05_bambu/options/) の短い試験片 VJ で 0.16 mm を試します。合格後に限り、該当部分だけ [J016](../../engineering/05_bambu/colors/J016/) に交換します。二重には取り付けません。
- 01～04 の造形方向、外壁、局所補強、サポートを維持します。予備を 10% 含め、紫 487 g、緑 68 g、オレンジ 517 g、赤 83 g が目安です。[サポート断面](../../engineering/Supports.html) を確認し、特に L02/F02 と長いリンクの裏側の溝を丁寧に清掃します。

## 3. ベースから手首まで

<p align="center">
  <img src="../../engineering/06_design/colors/J_L1.png" width="46%" alt="リーダー">
  <img src="../../engineering/06_design/colors/J_F1.png" width="46%" alt="フォロワー">
</p>

1. L に M3 を 46 本、PA2 を 29 本、F に M3 を 44 本、PA2 を 31 本振り分けます。[ねじ表](../../engineering/01_inputs/Fasteners.csv) は軸中心のねじを含みます。頭の高さと有効長も照合します。
2. [組立モデル](../../engineering/UnseenHand.html) で向きと順序を確認し、各機体のベース 00、支持部 01、基板台 02 を組みます。端子へのアクセスを残し、各ベースを 2 個のクランプで机の縁に固定できるか確認します。
3. 各軸に対応するホーンを合わせ、J1～J4 の反対側の従動ディスクが自由に回ることを確認します。旋回台 10 と肩の支持部 11、上腕 20、前腕 30、手首支持部 31、手首 40 の順に位置関係を確認します。固定前のリンクを支え、関節を無理に曲げないでください。
4. 手首を閉じる前に J5 の結線を済ませます。L は基部 L50、グリップ L51、レバー L60 を合わせ、レバーの全行程で線を挟まないか調べます。F は駆動側の F50I とスライド側の F60 を別々に組みます。

## 4. 平行グリッパーの組み立て

<p align="center">
  <img src="../../engineering/04_cad/illustrations/exG.png" width="30%" alt="F50–F65">
  <img src="../../engineering/04_cad/illustrations/seat.png" width="30%" alt="MF106 / F65">
  <img src="../../engineering/04_cad/illustrations/rods.png" width="30%" alt="F62L / F62R">
</p>

<p align="center">
  <img src="../../engineering/04_cad/illustrations/comb.png" width="30%" alt="T74">
  <img src="../../engineering/04_cad/illustrations/gauge.png" width="30%" alt="T82">
  <img src="../../engineering/04_cad/illustrations/engage.png" width="30%" alt="F61 / F63">
</p>

_組立図の色は部品識別用です。印刷時は J 版のプレート一覧を参照してください。_

[治具](../../engineering/05_bambu/tools/) T74、T82 と図解マニュアル D 章を使います。G はグリッパーの座標系です。背面図では左右が逆に見えるので、刻印を確認してください。

1. F50I の背面ねじ 4 本を取り付けます。小歯車 F61 の突起 4 本が駆動ホーンの穴に均等に当たることを確認してから固定します。位置ずれをねじの締め付けで補うと、一部の突起に荷重が集中し、破損するおそれがあります。
2. F60 に MF106 を 2 個、フランジが外側の F65 を向くように置きます。F65 と M3 × 6 を各 2 個使い、内輪だけを押さえます。ラックの背を支える外輪が自由に回ることを確認します。
3. 左右の爪 F62L/R の両方に、切断していないシャフト 2 本を通します。軸間は 32 mm です。シャフトの中央をそろえ、把持面を向かい合わせ、開口を 74 mm にします。先端側から T74 を入れ、リブをラックに向けます。
4. F63 を背面から歯が中央を向くように入れます。フランジをかわすため、左右のラックをそれぞれ 0.84 mm 内側に寄せます。F64 はまだ挿しません。両軸を同時に 4 か所の軸受け溝へはめます。歯先に荷重をかけず、保持爪をたたかないでください。
5. 開口 74 mm のままラックを支え、先端方向に T74 をまっすぐ抜きます。各 F63 を外側へ 0.84 mm 戻し、段差が掛かり角穴がそろったら、背面の窓から F64 を細い端から挿します。
6. 左右対称に開口を 82 mm に広げ、T82 の切り欠きをねじの通り道に合わせます。各把持面が中心から 41 mm の位置にあることを確認します。F61 が両方のラックに同時にかみ合うように駆動部を合わせます。抵抗があれば戻して歯の位置を確認します。
7. 前枠を PA2 × 6 の 3 本で固定します。T82 を外し、治具や工具の取り残しがないか確認します。幾何学上の開口 0～84 mm には約 334.4° の回転が必要です。ソフトウェア上の可動範囲は両端に余裕を持たせます。

## 5. ケーブルとカバー

[配線表](../../engineering/01_inputs/BUS_lengths.csv) を見て、コネクターの出口間で実際に曲がる長さを測ります。各区間の設計値は 150 mm で、区間 34 は約 145.6 mm の可とう部を必要とします。側面から溝へ線を置き、旋回台、肩、手首、末端に自由な曲がりを残します。想定外径はサーボ線 3.2 mm、カメラ線 4 mm です。カメラ用の経路は公称約 684 mm で、カメラ本体、ケーブル、スペーサー、カメラ用ねじは含みません。

| 経路 | ベースから先端への位置順 |
|---|---|
| L バス | L03 L04 L23 L22 L33 L32 L42 L43 |
| F バス | F03 F04 F23 F22 F33 F32 F42 F43 |
| カメラ | F05 F13 F25 F24 F35 F34 F41 F52 |

表は位置の対応です。外す方向は [カバーの動作図](../../workshop/Service.html) で確認します。F43 は爪を解放して約 2.5 mm 浮かせ、56b を避けて肘側へ斜めに抜きます。カメラ側は F41 より先に F52 を外します。10 回着脱して圧痕、白化、割れを確認してください。

## 6. 動作確認と変更の提案

電源の適合を確認し、別途用意した制御環境で ID、原点、回転方向、動作制限、レバーと開口の対応を校正します。カメラを付けず、近距離で低速・無負荷から始めます。線の張り、カバーの浮き、爪の傾き、歯の引っ掛かりがあれば中止します。各段階で問題がないことを確認してから 50 g、100 g と進み、電流、温度、たわみ、滑り、再現性を [測定票](../../engineering/Fit_Check.html) に記録します。

水平 160 mm の試験経路に 100 g を載せた計算では、余裕分を含むピークトルクは J2 が 0.736 N·m、J3 が 0.786 N·m でした。幾何学上の最大半径 482.8 mm では無負荷でも推定 1.423 N·m となり、[C018 の定格](https://ftservo.github.io/ftservo-wiki/en/products/models/st-3215-c018/main/) 約 0.981 N·m を上回ります。カメラ 30 g とケーブル 15 g を追加した場合、トルク条件を満たしたのは 18 ケース中 8 ケースです。重量を変更したら再計算してください。

`engineering/` 内で Python 3.12 を使い、`-O` を付けずに `python src/verify.py` を実行します。再スライスは [再構築の手順](../../engineering/src/README.md) を参照してください。修正はコピー上で行い、提案には部品番号、スライサーの版、設定、実測値、再現手順を添えます。解析と実測を区別し、[ライセンス](../../LICENSING.md) を確認してください。

![配線カバー · BUS / CAM](../../workshop/cable-map.png)

[概要](README.md) · [部品カタログ](PARTS.md) · [対話式チェックリスト](../../print/v0.2.2/Checklist.html#ja) · [図解マニュアル](../../engineering/Guide_zh-TW.pdf)
