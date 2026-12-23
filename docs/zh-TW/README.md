# SO-ARM103 · Unseen Hand 不可視之手

[English](../en/README.md) · **繁體中文** · [हिन्दी](../hi/README.md) · [Español](../es/README.md) · [Français](../fr/README.md) · [العربية](../ar/README.md) · [বাংলা](../bn/README.md) · [Русский](../ru/README.md) · [Português](../pt/README.md) · [Bahasa Indonesia](../id/README.md) · [日本語](../ja/README.md)

**3D 組裝與藏線** · [主動臂 · 21 步](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=zh-TW#L/prep) · [從動臂 · 32 步](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=zh-TW#F/prep) · [相機線路](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=zh-TW#F/camroute)

> **[v0.2.2 · F50I · B201](README.md#f50i)**　請搭配 **03 橘色 v0.2.2** 與 v0.2.1 的 01、02、04。新版橘色已用一件 F50I 取代舊圖中的 F50。若已印好舊版橘色，升級只需補印 F50I，免裝舊款馬達卡座。
>
> [v0.2.1 · L10 / F10](../../print/v0.2.1/README.md) · [01 紫色](../../print/v0.2.1/01_Leader_Purple_X1C_PETG_04_UH02H.3mf) · [03 橘色](../../print/v0.2.2/03_Follower_Orange_X1C_PETG_04_UH02H.3mf) · [L10](../../print/v0.2.1/reprint/L10_Leader_Purple_X1C_PETG.3mf) · [F10](../../print/v0.2.1/reprint/F10_Follower_Orange_X1C_PETG.3mf)

[組裝與驗收](BUILD.md) · [零件目錄](PARTS.md) · [互動清點表](../../print/v0.2.2/Checklist.html#zh-TW) · [圖解製作手冊](../../engineering/Guide_zh-TW.pdf)

<a id="f50i"></a>

## F50I · 夾爪與 B201 腕部相機一體座

[專案首頁](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/?lang=zh-TW) · [核對 F50I 孔距](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/f50i/START.html?lang=zh-TW#checker) · [3D 拆裝演示](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/f50i/F50_B201_3D.html?lang=zh-TW#service) · [繁中組裝手冊](../f50i/F50_B201_Guide_zh-Hant.pdf)

**[橘色整套 · 03](../../print/v0.2.2/03_Follower_Orange_X1C_PETG_04_UH02H.3mf)** · [只補印 F50I](../f50i/print/F50I_Orange_B201_X1C_PETG.3mf) · [核對卡 · 1:1](../f50i/F50I_Fit_1to1.pdf) · [選印試裝片](../f50i/optional_fit/TEST_ONLY_B201_M2p5.3mf)

| ![夾爪與 B201 腕部相機一體座](../f50i/images/hero_1800.png) | ![B201 · M2.5 × 9 mm](../f50i/images/standoffs_1600.png) |
|---|---|

保留 B201（IMX291）外框，板子尺寸為 38 × 38 × 1.5 mm。請實測內孔水平與垂直中心距，兩者須相等，且落在 27.8–29.2 mm。圖示 28 mm 由照片推估，尚未實體試裝。

1. 斷電並拔除 USB。將 F50I 裝到 J5 舵盤，裝入 F6 和 F61。**先裝 F60，再裝相機**，以免導向框撞到鏡筒。
2. 在工作台上讓鏡頭朝自己，從正面左上、右下兩個內孔穿入 M2.5 × 5 mm 螺絲，將兩支 M2.5 × 9 mm 雙母銅柱固定在板背。螺絲共需四顆，前後各兩顆。
3. 柱腳離斜面約 2 mm，順斜面向下滑到兩槽對正，再往後貼合，從背面交替輕鎖另兩顆螺絲。確認插頭有空間，將 USB 線穿過中央窗口引至 F52，腕部預留活動餘長。

握住主動臂帶它移動，再以食指操作扳機。設計目標是讓從動臂跟隨示教姿態，透過齒輪和兩條齒條讓夾指平行開合。兩臂的 PETG 骨架採用圓滑分岔的樹枝造型，24 片可拆線蓋遮住伺服線，也為腕部相機預留獨立通道。

![正面 · SO-ARM103 · UH02H J](../../engineering/06_design/colors/J_cover.png)

紫綠色主動臂配有握把和扳機，橘紅色從動臂搭載平行夾爪。　[**圖庫 · 18 PNG**](GALLERY.md)

**[組裝與驗收指南](BUILD.md)** · [五金清單](../../engineering/01_inputs/BOM.csv) · [可編輯 CAD](../../print/v0.2.2/README.md) · [建模程式](../../engineering/src/) · [參與改良](../../CONTRIBUTING.md)

> **UH02H 數位樣機 · J 配色。** 已檢查數位幾何、切片與部分動作路徑。實物裝配、夾持、疲勞壽命和 **100 g** 負載仍待驗收。空載也請避免全伸。上電前務必核對主動臂供電。本版提供機構與離線模擬，未包含實機控制程式或韌體。

## 從哪裡開始

**[整合工作包 · 141 MB · v0.2.0](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/UnseenHand_J_Workshop.zip)**　·　[完整工程包 · 738 MB · v0.2.0](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/UnseenHand_UH02H_J_Full.zip)　·　[校驗碼](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/SHA256SUMS.txt)

> v0.2.0 壓縮包保留初版的 01 和 03。列印時請改用上方連結的新版檔案。

[00 · 配合試片](../../engineering/05_bambu/colors/Trials/00_Calibration_X1C_PETG_04_UH02H.3mf)　·　[A4 · PDF](../../workshop/FieldCard_zh-TW.pdf)　·　[3D · v0.2.2](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/Service.html#F50I)

- **準備列印**　解壓縮整合工作包，用瀏覽器開啟 `J_Print/START.html`。先試印 00，再依下表下載最新版 01 至 04 各印一份，略過壓縮包內的舊版色檔。
- **研究設計**　解壓縮完整工程包，從 `v02/START.html` 進入。若下載整個倉庫，請開 [engineering/START.html](../../engineering/START.html)。GitHub 會顯示 HTML 原始碼，互動檢視請下載後用支援 WebGL 2 的新版瀏覽器開啟。
- **找零件與拆蓋**　下載 [J 版檢視器](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/Service.html)，點選「零件清點」，輸入 `F52` 即可看到相機出口蓋所在的紅色第 1 盤，並能模擬退蓋。離開前請匯出 JSON。另附 [雙面 A4 工作卡](../../workshop/FieldCard_zh-TW.pdf)，PDF 勾選狀態與網頁各自儲存。

11 種語言的指南及零件目錄都沿用圖面件號。開頭的 `L` 和 `F` 代表主動臂和從動臂，末尾的 `L` 和 `R` 代表左右側，例如 `F62L`、`F62R`。`BUS` 是伺服線，`CAM` 是相機預留線。製作手冊、工程圖與原始互動工具以繁體中文編寫。

## 四個正式列印專案

| Bambu Studio 工程 | 內容 | 件數 | 盤數 | PETG | 預估時間 |
|---|---|---:|---:|---:|---:|
| [01 紫](../../print/v0.2.1/01_Leader_Purple_X1C_PETG_04_UH02H.3mf) | 主動臂骨架、腕組、握把根座和扳機 | 11 | 2 | 442.50 g | 44 時 08 分 |
| [02 綠](../../print/v0.2.1/02_Leader_Green_X1C_PETG_04_UH02H.3mf) | 握把 L51 和 8 片線蓋 | 9 | 2 | 61.55 g | 7 時 16 分 |
| [03 橘](../../print/v0.2.2/03_Follower_Orange_X1C_PETG_04_UH02H.3mf) | 從動臂骨架、腕組、夾爪框與傳動 · F50I | 18 | 4 | 469.53 g | 48 時 41 分 |
| [04 紅](../../print/v0.2.1/04_Follower_Red_X1C_PETG_04_UH02H.3mf) | 左右兩指和 16 片線蓋 | 18 | 2 | 74.72 g | 13 時 11 分 |
| **合計** | **一主一從** | **56** | **10** | **1,048.30 g** | **113 時 15 分** |

含支撐與邊緣，[試片](../../engineering/05_bambu/colors/Trials/00_Calibration_X1C_PETG_04_UH02H.3mf)、治具和重印另計。列印條件為 X1 Carbon、0.4 mm 噴嘴、紋理 PEI、Generic PETG。每個專案使用一色，無須 AMS。保留原擺向與逐件設定。各色檔盤號重新起算，請核對 [逐盤清單](../../print/v0.2.2/checks/parts.csv)。

## 設計特色

沿用 [TheRobotStudio SO-101](https://github.com/TheRobotStudio/SO-ARM100) 的關節布局與示教方式，改造 [Robonine SO-102](https://github.com/roboninecom/SO-ARM102) 的平行夾爪。這是獨立衍生設計。硬體以一套 SO-ARM101 Pro Kit、兩根完整的 **Ø6 × 125 mm** 光軸及兩顆 **6 × 10 × 3 mm MF106** 法蘭軸承為目標。列印前請先核對實收的螺絲、伺服型號與線長。

- **骨架**　以 16 組三維拓樸最佳化結果指引四支長臂的分岔與粗細，保留關節、鎖點和走線空間，再重建圓角實體。握把、扳機與夾指也採透空造型。可查閱 [密度場](../../engineering/06_design/Topology.html) 與 [建模程式](../../engineering/src/grove.py)。
- **夾爪**　18 齒小齒輪帶動兩條反向齒條，兩指共同滑行於雙光軸，兩顆軸承支撐齒條背面。幾何開口 **0–84 mm**，實際軟限位必須另留餘量。[夾爪組立 STEP](../f50i/reference/SO103_F50I_Gripper_40mm.step)
- **藏線**　[840 組對照](../../engineering/06_design/conceal/paths.html) 顯示，延長線蓋後伺服線可見投影面積較短蓋降低約 **44.1%**，含相機預留線時降低約 **40.9%**。計算不含接頭、陰影與雙臂互遮。關節旁保留自然活動彎。相機、相機線、銅柱和螺絲另備。

## 機構與動作示意

以下為 CAD 渲染和動作模擬。實機夾持力與可搬運重量仍待量測。

| ![前臂 L30 的鏤空骨架](../images/j/02_Branch_frame.png) | ![可拆式綠色線蓋](../images/j/04_Cable_covers.png) |
|---|---|
| **前臂 L30 的鏤空骨架**  <br>肋條沿孔洞邊緣分岔，在兩端匯入實心的關節固定座。 | **可拆式綠色線蓋**  <br>拆蓋後可檢查伺服線。關節旁的線材留有餘量，方便手臂轉動。 |
| ![平行夾爪分解圖](../images/j/06_Parallel_gripper.png) | ![B1 試塊夾取模擬](../images/j/07_Grip_simulation.png) |
| **平行夾爪分解圖**  <br>小齒輪 F61 帶動兩條齒條反向移動，兩支夾指共用同一對光軸。 | **B1 試塊夾取模擬**  <br>夾指沿試塊 40 mm 寬的方向對稱閉合，開口中心保持不動。 |
| ![雙臂同步模擬](../images/j/01_Teleoperation.png) | ![低障礙搬運模擬](../images/j/08_Transfer_simulation.png) |
| **雙臂同步模擬**  <br>紫色主動臂示範姿態，橘色從動臂跟隨，夾住藍色方塊。 | **低障礙搬運模擬**  <br>搬運邊長 75 mm 的立方體時，可觀察方塊底面與障礙物之間的間隙。 |

[圖庫 · 18 PNG](GALLERY.md)

## 工程資料與重建

| 用途 | 檔案 |
|---|---|
| 修改模型 | [主動臂 STEP](../../engineering/04_cad/UH02H_Leader.step) · [從動臂 STEP](../../engineering/04_cad/UH02H_Follower.step) · [分件 STEP](../../engineering/04_cad/STEP/) · [STL](../../engineering/04_cad/STL/) |
| 核對鎖點 | [螺絲表](../../engineering/01_inputs/Fasteners.csv) · [線長表](../../engineering/01_inputs/BUS_lengths.csv) · [裝配模擬](../../engineering/UnseenHand.html) |
| 檢視動作 | [主動臂 URDF](../../engineering/04_cad/kinematics/UH02_Leader.urdf) · [從動臂 URDF](../../engineering/04_cad/kinematics/UH02_Follower.urdf) · [力矩數據](../../engineering/03_analysis/colours/torque.csv) |
| 檢查列印 | [支撐剖面](../../engineering/Supports.html) · [儲存參數](../../engineering/05_bambu/saved_parameters.json) · [獨立重切](../../engineering/05_bambu/colors/reslice_colors.json) |
| 驗證版本 | [工程檢查](../../engineering/QA.json) · [完整重建說明](../../engineering/src/README.md) · [檢查程式](../../engineering/src/verify.py) |

URDF 供視覺化與正向運動學使用，請保留旁邊的網格資料夾。若要核對工程快照，使用 Python 3.12 在倉庫根目錄執行以下指令。

~~~sh
python -B engineering/src/verify.py
~~~

請參閱 [授權範圍](../../LICENSING.md)、[改造與出處](../../engineering/NOTICE.md) 和 [上游版本紀錄](../../engineering/01_inputs/upstream.json)。歡迎附上件號、列印條件與量測結果[回報問題](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/issues)。

[組裝與驗收](BUILD.md) · [零件目錄](PARTS.md) · [Engineering](../../docs/ENGINEERING.md) · [GitHub Releases](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases) · [LICENSE](../../LICENSING.md)
