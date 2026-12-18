# SO-ARM103 · J · v0.2.1

**轉台補印**　如果其餘零件已完成，只需補印 [紫色 L10](reprint/L10_Leader_Purple_X1C_PETG.3mf) 和 [橘色 F10](reprint/F10_Follower_Orange_X1C_PETG.3mf)，每件一份。拆支撐時，保留轉台內側連到下橫肋的中央支肋。每份切片估計約 49.57 g，含支撐，約 4 小時 41 分。

**Reprinting an existing pair?** Use one [purple L10](reprint/L10_Leader_Purple_X1C_PETG.3mf) and one [orange F10](reprint/F10_Follower_Orange_X1C_PETG.3mf). Keep the new central rib in place when removing supports. Each single-part project takes about 4 h 41 min and 49.57 g including supports.

![Original and repaired 3MF sections with actual model extrusion paths](section.png)

## 四色完整列印 · Full pair

第一次製作請依組裝指南先印試片，再使用下列四檔各一次。L10、F10 已包含在內。v0.2.0 壓縮包保留舊版轉台。請以這裡的 01、03 取代舊檔。綠色 02 含 L51 握把及八個線蓋。兩臂都沿用原來的配線和五金。

For a new pair, run the fit samples from the build guide, then use each of the four projects below once. Both turrets are already included. Replace the 01 and 03 projects in any v0.2.0 kit with these versions. Projects 02 and 04 are byte-identical to the original release.

| Project · 專案 | Parts · 件 | Plates · 盤 | Turret · 轉台 | PETG | Time |
|---|---:|---:|---|---:|---:|
| [01 Purple · 主動臂紫](01_Leader_Purple_X1C_PETG_04_UH02H.3mf) | 11 | 2 | L10 · 2 | 442.50 g | 44 h 08 |
| [02 Green · 主動臂綠](02_Leader_Green_X1C_PETG_04_UH02H.3mf) | 9 | 2 | — | 61.55 g | 7 h 16 |
| [03 Orange · 從動臂橘](03_Follower_Orange_X1C_PETG_04_UH02H.3mf) | 18 | 4 | F10 · 2 | 465.86 g | 47 h 38 |
| [04 Red · 從動臂紅](04_Follower_Red_X1C_PETG_04_UH02H.3mf) | 18 | 2 | — | 74.72 g | 13 h 11 |
| **Total · 合計** | **56** | **10** | | **1,044.63 g** | **112 h 12** |

[Bambu Studio combined project · 11 盤合併工程](combined/UnseenHand_SO101x102_PETG_X1C_04_v02H.3mf) includes additional plates. L10 is on 5 and F10 on 6. Avoid printing duplicate parts when using the four colour projects. Open the files as projects to keep object overrides. The estimates use X1 Carbon, 0.4 mm, textured PEI and Generic PETG. The two turrets use 0.20 mm layers, five walls, six top and bottom layers, 30% gyroid and supports.

[Checklist · 11 languages](Checklist.html) · [零件清單及稽核 · 56 parts](checks/parts.csv) · [繁體中文剖面圖](section_zh.png) · [SHA-256](SHA256SUMS.txt)

## 轉台修正 · Turret geometry

原本的開窗切到了中央支肋。雖然外圈仍然連通，但支肋端面中心到下橫肋相隔 7.18 mm。新版用漸變曲面將原支肋接回橫肋，未改動伺服安裝位置、螺絲孔及藏線蓋。圖中橘色是新增材料的標示，實際列印與轉台同色。已驗證數位模型及切片，實際裝機、耐久與承重仍待測試。

The original window cut left a rib ending in free space. The rest of the turret kept the mesh connected. A loft now overlaps the existing rib and the lower rail. It adds 215.51 mm³ per turret and uses the original mounting geometry and hardware. Orange marks added stock in the diagram. Each printed turret uses one colour.

| Part | STEP · design axes | STL · print axes |
|---|---|---|
| L10 | [Leader solid](cad/L10%20-%20Turret.step) | [Leader mesh](cad/L10%20-%20Turret.stl) |
| F10 | [Follower solid](cad/F10%20-%20Turret.step) | [Follower mesh](cad/F10%20-%20Turret.stl) |

## Checks and limits

- The [CAD report](checks/cad.json) records the STEP round trip and single closed STL shell with 129,958 triangles per turret. In print coordinates the line at X = −0.28301352 and Z = 19.582 mm now passes through uninterrupted material across the former 7.179 mm gap.
- Bambu Studio 02.08.02.61 sliced all four projects, both single-part reprints and the combined project without plate warnings. [Plate results](checks/projects.json) include total material. [Net masses](checks/net_g.json) come from model extrusion alone. Each repaired turret uses approximately 47.42 g in the standard colour projects.
- The [model extrusion check](checks/model_paths.json) found paths spanning the repaired region at each of 20 sampled model heights from 17.6 through 21.4 mm in all six placements. Entries give the number of connected path groups that cross the test window and the buffered path area in mm². Travel and support moves are excluded.
- Screening all 56 installed parts combined shell checks, skeleton endpoints at 0.38 and 0.50 mm voxel pitches, planar end-face probes and section review. The counts in the CSV are screening candidates. Openings for mounts, slots, rod ends and rack features were retained. No additional matching rib break was found. Small or nonplanar defects can escape these checks.
- The new rib had [6.29 mm minimum separation](checks/clearance.json) from fixed base geometry in 561 sampled yaw positions per arm between −70° and +70°. [Nearby wire samples](checks/cables.json) use a padded bounding box and the existing cable routes. These digital checks do not establish physical clearance, strength, fatigue life or payload.
- The original engineering snapshot, older ZIPs, renders, full assembly STEP files and simulations represent v0.2.0. Use the replacement component STEP files above in the original part frames. Keep the old release checksums separate from this folder's manifest.

[Rebuild and check](src/README.md) · [Project and notices](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/blob/main/LICENSING.md)
