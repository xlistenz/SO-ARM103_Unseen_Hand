# SO-ARM103 · Unseen Hand 組裝與驗收指南

[English](../en/BUILD.md) · **繁體中文** · [हिन्दी](../hi/BUILD.md) · [Español](../es/BUILD.md) · [Français](../fr/BUILD.md) · [العربية](../ar/BUILD.md) · [বাংলা](../bn/BUILD.md) · [Русский](../ru/BUILD.md) · [Português](../pt/BUILD.md) · [Bahasa Indonesia](../id/BUILD.md) · [日本語](../ja/BUILD.md)

**3D 組裝與藏線** · [主動臂 · 21 步](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=zh-TW#L/prep) · [從動臂 · 32 步](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=zh-TW#F/prep) · [相機線路](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=zh-TW#F/camroute)

> **[v0.2.2 · F50I · B201](README.md#f50i)**　請搭配 **03 橘色 v0.2.2** 與 v0.2.1 的 01、02、04。新版橘色已用一件 F50I 取代舊圖中的 F50。若已印好舊版橘色，升級只需補印 F50I，免裝舊款馬達卡座。
>
> [v0.2.1 · L10 / F10](../../print/v0.2.1/README.md) · [01 紫色](../../print/v0.2.1/01_Leader_Purple_X1C_PETG_04_UH02H.3mf) · [03 橘色](../../print/v0.2.2/03_Follower_Orange_X1C_PETG_04_UH02H.3mf) · [L10](../../print/v0.2.1/reprint/L10_Leader_Purple_X1C_PETG.3mf) · [F10](../../print/v0.2.1/reprint/F10_Follower_Orange_X1C_PETG.3mf)

[專案簡介](README.md) · [零件目錄](PARTS.md) · [互動清點表](../../print/v0.2.2/Checklist.html#zh-TW) · [圖解製作手冊](../../engineering/Guide_zh-TW.pdf)

## F50I · [夾爪與 B201 腕部相機一體座](README.md#f50i)

斷電並拔除 USB。將 F50I 裝到 J5 舵盤，裝入 F6 和 F61。**先裝 F60，再裝相機**，以免導向框撞到鏡筒。

腕組先與 J4 分離，J5 和 F6 保持未接線。由 +X 側滑入 F6，背面四顆 PA2 × 6 先鎖 41、48，再透過 F40 維修孔對準 47、46 後鎖入。合腕前接好 J5。

[專案首頁](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/?lang=zh-TW) · [核對 F50I 孔距](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/f50i/START.html?lang=zh-TW#checker) · [3D 拆裝演示](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/f50i/F50_B201_3D.html?lang=zh-TW#service) · [繁中組裝手冊](../f50i/F50_B201_Guide_zh-Hant.pdf)

[專案簡介](README.md) · [109 頁製作手冊](../../engineering/Guide_zh-TW.pdf) · [配合與驗收紀錄](../../engineering/Fit_Check.html)

這份指南適用於 UH02H 機構、J 分色。J016 是另一種卡扣尺寸。製作手冊第 7–10 頁核對分色，C 章裝兩臂，D 章裝夾爪，第 45–67 頁處理藏線，第 104–105 頁核對切片與力矩。原始圖面、手冊和工程頁採用繁體中文，11 種語言均使用相同件號。

**[整合工作包 · 141 MB · v0.2.0](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/UnseenHand_J_Workshop.zip)**　·　[完整工程包 · 738 MB · v0.2.0](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/UnseenHand_UH02H_J_Full.zip)　·　[校驗碼](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/SHA256SUMS.txt)

> v0.2.0 壓縮包保留初版的 01 和 03。列印時請改用上方連結的新版檔案。

[00 · 配合試片](../../engineering/05_bambu/colors/Trials/00_Calibration_X1C_PETG_04_UH02H.3mf)　·　[A4 · PDF](../../workshop/FieldCard_zh-TW.pdf)　·　[3D · HTML](../../workshop/Service.html)

## 1．清點與供電

以 [SO-ARM101 Pro Kit 出貨表](https://robotkingdom.com.tw/product/so-arm101-ai-arm-kit-pro-3d/) 作為採購參考。依 [五金表](../../engineering/01_inputs/BOM.csv) 和 [逐孔螺絲表](../../engineering/01_inputs/Fasteners.csv) 核對實收品。以下為設計需求，尤其要確認不同批次的螺絲與線長。

| 分組 | 項目 |
|---|---|
| 主動臂 | L1、L3 使用 STS3215-C044，L2 用 C001，L4 至 L6 用 C046 |
| 從動臂 | F1 至 F6 各一顆 STS3215-C018 |
| 固定與配線 | XIAO 伺服控制板 2 塊、桌夾 4 把、USB-C 資料線 2 條、套件電源與 DC 線、三芯伺服線 12 段 |
| 舵盤 | 驅動盤 12 個，兩臂 J1 至 J4 共用量為 8 個背盤 |
| 螺絲 | 低圓頭 M3 × 6 共 90 顆，PA2 × 6 自攻螺絲共 60 顆，中心螺絲已計入 |
| 從動臂追加件 | 完整 Ø6 × 125 mm 光軸兩根、MF106 法蘭軸承兩顆，內徑 6、外徑 10、寬 3 mm |

**裝配時拔除電源和 USB。** 套件列有 5 V 供應器與 7.4 V 主動臂伺服。[C001 原廠資料](https://ftservo.github.io/ftservo-wiki/products/models/st-3215-c001/main/) 標示工作電壓 6–7.4 V。核對控制板、馬達、供應器銘牌、接線與極性，先請供應商確認允許的接法與供電。禁止把從動臂 12 V 電源接到主動臂。若要加裝相機，請另備相機、線材、銅柱和螺絲。

## 2．先測配合再印整套

1. 用 Bambu Studio 開啟完整的 [00 試片工程](../../engineering/05_bambu/colors/Trials/00_Calibration_X1C_PETG_04_UH02H.3mf)。先印 00A 配合，再核對 00B 傳動、00C 細枝。三盤 28 件另計約 97.78 g、14 小時 53 分。每個重要配合都要用相應的實際料卷複驗。
2. 設定基礎為 X1 Carbon、0.4 mm 噴嘴、紋理 PEI、Generic PETG。噴嘴 255 °C、熱床 70 °C、首層 0.20 mm、流量比 0.95、體積速度上限 10 mm³/s。保留 [專案參數](../../engineering/05_bambu/saved_parameters.json)、[逐件設定](../../engineering/05_bambu/process_by_part.csv) 及原擺向。實際溫度、乾燥和流量依料卷與機器校正。切片後檢查細枝、橋接與支撐接觸面。
3. 冷卻清理後試兩軸滑動，觀察 Q05 的軸扣有無白化。Q06、Q07、Q10 確認軸承座、墊片與讓位，Q08 確認四柱同步入孔。軸承本體外，法蘭外徑 **11.2 mm、厚 0.60 mm** 為設計假設，必須實測。
4. 標準 H 蓋每側扣量 0.21 mm。清好 Q12、Q13 仍太緊，先印 [選配工程](../../engineering/05_bambu/options/) 的 VJ 短樣。通過後只換需要減扣量的 [J016 蓋片](../../engineering/05_bambu/colors/J016/)，每側 0.16 mm。每個位置只裝一片。
5. 正式件 01 至 04 各印一次。預留 10% 後建議準備紫 487 g、綠 68 g、橘 517 g、紅 83 g，試片和治具另計。參閱 [支撐剖面](../../engineering/Supports.html)，仔細清出兩支長臂背面、L02、F02 和每道線槽，避免傷到細枝與卡舌。

## 3．裝配兩臂

<p align="center">
  <img src="../../engineering/06_design/colors/J_L1.png" width="46%" alt="主動臂">
  <img src="../../engineering/06_design/colors/J_F1.png" width="46%" alt="從動臂">
</p>

搭配 [裝配檢視器](../../engineering/UnseenHand.html) 和 [實寸分件圖](../../engineering/Parts_1to1_zh-TW.pdf)。[定位紙](../../engineering/Templates_1to1_zh-TW.pdf) 請選 100% 原尺寸並先量校正尺。手冊裝配步驟編號和印件代碼請分開看。

1. 分出 L、F 兩組。主動臂分配 M3 共 46 顆、PA2 共 29 顆。從動臂分配 M3 共 44 顆、PA2 共 31 顆。逐孔核對頭徑、有效咬合長度及螺絲是否觸底。
2. 確認 00 底座、01 支架、02 板座的位置。保留 USB、供電與訊號接頭空間。每臂雙夾固定在穩固桌緣，合底座之前先確認出線口沒有夾壓。
3. 核對各軸的舵盤側與背盤側。依圖裝 10 轉台、11 肩座、20 上臂、30 前臂、31 腕座與 40 腕部轉接座。托好尚未固定的連桿，確認背盤可以自由轉動。
4. **合腕前先接 J5 的兩個插頭。** 主動臂確認 L50 根座、L51 握把與 L60 扳機的活動空間。從動臂的 F50I 轉接座和夾爪傳動另行組裝。

## 4．平行夾爪與對齒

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

_組裝示意圖以識別色區分零件。列印請依 J 版分色盤表。_

以夾爪局部座標 G、[裝配順序](../../engineering/02_mechanism/assembly_sequence.json)、[量規工程](../../engineering/05_bambu/tools/) 和手冊 D 章為準。從背窗看時畫面左右會相反。

1. 先完成 F50I 背面四孔。套上 F6 舵盤，F61 的四支柱一起進入舵盤孔，確認貼平才安裝一顆 M3 × 6 中心螺絲。搖晃、偏心、螺絲觸底或柱位不均都要停下。[承力分析](../../engineering/03_analysis/grip/sharing/) 顯示接觸不平均可能使個別傳動柱過載。
2. 兩顆 MF106 放上 F60，法蘭朝 F65。每片墊片用一顆 M3 × 6 固定，只壓內圈。逐顆確認外圈可以自由轉動。這兩顆軸承用於齒條背托。
3. 每根光軸穿過兩個 F62 滑座，軸中心距 32 mm，先在框架外確認順滑。開口 74 mm，由指尖放 T74，導肋面朝齒條。F63 從背面送入，齒面朝中央，各向內偏移 0.84 mm，暫不放定位銷。
4. 托住兩根光軸，均勻壓入四個端座。維持開口 74 mm，往指尖方向取出 T74。將齒條往外推回卡肩，兩支 F64 窄端先進，從背窗穿過對應方孔。卡住時先退回確認卡肩。
5. 放入 T82，兩側各距中心 41 mm。保留鎖孔通道，使 F61 同時嚙合兩側齒條。檢查編碼器兩端餘量，前架用三顆 PA2 × 6 固定。移除所有量規。82 mm 是對齒開口，84 mm 是幾何上限。控制軟限位要依實測往內留餘量。

## 5．藏線與拆裝

使用 [J 版線蓋檢視器](../../workshop/Service.html) 與 [線長表](../../engineering/01_inputs/BUS_lengths.csv)。量兩端插頭出線口之間的可彎長度。標稱 150 mm 的 34 段在模型中需要約 145.6 mm，不能將硬插頭計入。

| 路徑 | 從底座至腕部的蓋片 |
|---|---|
| 主動臂 BUS | L03、L04、L23、L22、L33、L32、L42、L43 |
| 從動臂 BUS | F03、F04、F23、F22、F33、F32、F42、F43 |
| 從動臂 CAM | F05、F13、F25、F24、F35、F34、F41、F52 |

線束由側面放入，轉台、肩、肘、腕保留自然活動彎。伺服線等效包絡 Ø3.2 mm，相機預留 Ø4 mm，路徑約 684 mm，另核對插頭與端部餘量。F13 保留滑移空間。拆相機線先卸 F52 再取 F41。退蓋前鬆開卡舌，F43 小幅抬起後向肘部斜退，避開 56b。拆裝十次後檢查壓痕、鬆脫和白化。

## 6．實體驗收

- 斷電檢查夾線、白化、鬆蓋、滑座偏擺與齒面接觸。卡滯、裂紋、線材繃緊或跳蓋時立刻停止。不可硬扳鎖住的關節。
- 另備控制程式核對 ID、零位、方向、軟限位和扳機開度。電源確認後先無相機、近桌面、短行程慢速空載。通過後才逐步試 50 g、100 g。在 [實測表](../../engineering/Fit_Check.html) 記錄電流、溫升、撓度、滑落和重複性。
- 平桌 160 mm 路徑夾 100 g 時，含預留量的 J2、J3 峰值估計分別為 0.736、0.786 N·m。幾何半徑 482.8 mm 時，空載已約 1.423 N·m，高於 [C018 額定參考](https://ftservo.github.io/ftservo-wiki/en/products/models/st-3215-c018/main/) 約 0.981 N·m，請避免全伸。另加 30 g 相機及 15 g 線材，18 個案例通過力矩篩選的數量由 18 降至 8。改變重量前重新計算。

## 7．重建與改良

在未修改的倉庫執行 `python -B engineering/src/verify.py`。依 [重建說明](../../engineering/src/README.md) 產生新 CAD，獨立重切並比對數據。[URDF 說明](../../engineering/04_cad/kinematics/README.md) 列出單位與夾指連動關係。模型省略控制器、接觸及動力學。[提交改良](../../CONTRIBUTING.md) 時請附上件號、尺寸、列印參數及前後對照。

![藏線蓋 · BUS / CAM](../../workshop/cable-map.png)

[專案簡介](README.md) · [零件目錄](PARTS.md) · [互動清點表](../../print/v0.2.2/Checklist.html#zh-TW) · [圖解製作手冊](../../engineering/Guide_zh-TW.pdf)
