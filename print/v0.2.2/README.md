# SO-ARM103 · F50I · B201 · v0.2.2

[網站 / Website](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/) · [互動清點表 / Checklist](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/Checklist.html) · [11 languages](../../docs/README.md) · [SHA-256](SHA256SUMS.txt)

**只更換了 03 橘色第 3 盤的 F50。** 新的一體式 F50I 已包含腕部相機座。其他 17 件、F10 轉台修正及原本的四盤配置均保留。已印好原版時，可[只補印 F50I](../../docs/f50i/print/F50I_Orange_B201_X1C_PETG.3mf)，不需要再印 F50 或外掛式馬達卡座。

**The new [03 Orange](03_Follower_Orange_X1C_PETG_04_UH02H.3mf) replaces F50 on plate 3 with a single F50I carrier.** The other 17 objects retain their meshes, positions and settings, including the previous F10 repair. For an existing arm, [print just F50I](../../docs/f50i/print/F50I_Orange_B201_X1C_PETG.3mf). The old combined file and historical bundles still contain F50.

![F50I carrier assembled with the B201 camera](../../docs/f50i/images/hero_1800.png)

## 完整列印 / Print one pair

| Project | Parts | Plates | PETG | Estimated time |
|---|---:|---:|---:|---:|
| [01 紫 Purple](../v0.2.1/01_Leader_Purple_X1C_PETG_04_UH02H.3mf) | 11 | 2 | 442.50 g | 44 h 08 |
| [02 綠 Green](../v0.2.1/02_Leader_Green_X1C_PETG_04_UH02H.3mf) | 9 | 2 | 61.55 g | 7 h 16 |
| [03 橘 Orange · F50I](03_Follower_Orange_X1C_PETG_04_UH02H.3mf) | 18 | 4 | 469.53 g | 48 h 41 |
| [04 紅 Red](../v0.2.1/04_Follower_Red_X1C_PETG_04_UH02H.3mf) | 18 | 2 | 74.72 g | 13 h 11 |
| **合計 Total** | **56** | **10** | **1,048.30 g** | **113 h 15** |

用 Bambu Studio 以專案開啟。保留擺向、支撐與個別物件設定。橘色第 3 盤含 F60、F50I 兩件。先印 [00 配合試片](../../engineering/05_bambu/colors/Trials/00_Calibration_X1C_PETG_04_UH02H.3mf)。相機板孔位未確認時，可先印 [B201 試裝片](../../docs/f50i/optional_fit/TEST_ONLY_B201_M2p5.3mf)。

Open as a project in Bambu Studio. Keep the orientations, support settings and object overrides for X1 Carbon, 0.4 mm nozzle, textured PEI and Generic PETG. Plate 3 contains **F60 + F50I**. F50I uses 0.16 mm layers, five walls, seven top and bottom layers, 30% gyroid, 38° snug supports and a 4 mm outer brim. The [optional B201 coupon](../../docs/f50i/optional_fit/TEST_ONLY_B201_M2p5.3mf) is a 4.2 g fit check, excluded from the totals.

| Plate 3 · Bambu Studio | M2.5 hardware |
|---|---|
| ![F60 and F50I on the third plate](checks/plate_3.png) | ![Front and rear screws and two brass posts](../../docs/f50i/images/standoffs_1600.png) |

## 安裝 / Installation

1. 斷電、記錄走線並托住腕組。先裝 F50I、F6 與 F61，斜面保持空著。用 T82 將兩指對稱張開至 82 mm，讓 F60 和兩齒條一起入位。鎖好夾爪後取出量規。**最後才裝相機**。
2. 保留 38 × 38 × 1.5 mm 相機外框。用[等比例核對卡](../../docs/f50i/F50I_Fit_1to1.pdf)量兩方向的內孔中心距。長槽設計用於 27.8–29.2 mm 正方形孔列，28 mm 為照片估計。面向鏡頭，把兩支 M2.5 × 9 mm 雙母銅柱用 M2.5 × 5 mm 螺絲固定在左上、右下內孔背面。
3. 柱腳離斜面約 2 mm，沿斜面向下滑入。貼合後從背面交替輕鎖另外兩顆 M2.5 × 5 mm 螺絲。確認板子平直、接頭有空間，線材穿中央窗口到 F52，留出腕部活動餘長。檢查兩指、腕部與取景，再做手眼校正。

1. Disconnect power and USB. Support the wrist. Fit F50I, F6 and F61 with the camera platform empty. Set both jaws symmetrically to 82 mm using T82, engage both racks, secure F60 and remove the gauge. **Fit the camera last.** An installed lens obstructs the F60 insertion path.
2. Keep the 38 × 38 × 1.5 mm board frame. [Check the inner holes at actual size](../../docs/f50i/F50I_Fit_1to1.pdf). The slots accept a 27.8–29.2 mm square pattern. The 28 mm example is an estimate. Facing the lens, fasten two M2.5 × 9 mm female-to-female standoffs behind the upper-left and lower-right inner holes with two M2.5 × 5 mm screws.
3. Keep the feet about 2 mm clear of the inclined face. Slide the module down from above, seat both feet and lightly tighten two more M2.5 × 5 mm screws from the rear. Check for PCB flex and connector clearance. Route the lead through the window to F52 with slack at the wrist. Check travel and recalibrate the camera.

[繁中手冊 / Illustrated PDF](../../docs/f50i/F50_B201_Guide_zh-Hant.pdf) · [3D 拆裝 / Removal](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/f50i/F50_B201_3D.html#service) · [單件 STEP](../../docs/f50i/cad/F50I_Orange_B201.step) · [STL](../../docs/f50i/stl/F50I_Orange_B201.stl) · [40 mm 夾爪組立 / Reference assembly](../../docs/f50i/reference/SO103_F50I_Gripper_40mm.step)

## 檢查 / Verification

兩次切片時，第三盤支撐用量略有差異，整盤約 50.9 g、7 小時 10 分鐘。表中合計取自全盤切片，未計試片、相機和五金。尚未實印或試裝。舊工程圖、組立及負載計算仍使用舊 F50。

The [four-plate slice](checks/projects.json) and [plate 3 repeat](checks/replacement.json) completed without slicer warnings. Support generation varies slightly between slices. The [F50I path check](checks/F50I_layers.json) found 399 supported regions across 221 layers. The [parts inventory](checks/parts.csv) carries forward the earlier turret screening only for unchanged parts. The [camera carrier studies](../../docs/f50i/verification/README.md) document the new checks. Digital prototype only. Actual fits, cable clearance, image quality and payload require physical tests.

[Source](../../docs/f50i/source/README.md) · [Attribution](../../docs/f50i/notices/CHANGES.md) · [Licence map](../../LICENSING.md)
