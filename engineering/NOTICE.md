# 不可視之手 · UH02H　來源與改造說明

版次 v02H　修改日期 2026-12-15 至 2026-12-16（台灣時間）

本套數位試製檔整理了 SO-101 與 SO-102 的既有設計、修改件、重新設計的零件與獨立分析。未獲原作者、套件商、耗材商或列印機廠商認證。請讓這份說明與下列原始授權及出處隨製作檔保留。兩個原始儲存庫的檔案清單、固定版本網址及 SHA-256 列在 [upstream.json](01_inputs/upstream.json)。上游原檔置於 01_inputs 的 101 和 102 子目錄，檔名已攤平，內容未改動。

## SO-ARM100 / SO-ARM101

TheRobotStudio and contributors · [TheRobotStudio/SO-ARM100](https://github.com/TheRobotStudio/SO-ARM100/tree/141aea7bcac2744d92998e30268c413202a56f96) · 141aea7bcac2744d92998e30268c413202a56f96

[Apache License 2.0 原文](01_inputs/101/LICENSE)　保留來源模型、伺服幾何及 URDF 中既有的作者標示。

UH02H 修改了底座周邊、板座與插頭空間、驅動盤固定和工具進入孔、肩肘連桿、腕部及主動臂握持結構。沿用關節順序與主要軸位。連桿在保留介面的設計域內做多工況材料分布最佳化，按列印需求將結果重建為實體。兩臂另加入上下錯位、遮蔽視線的可拆式伺服線蓋與關節過渡空間，H 與 J 採用兩種卡扣凸出量，從動臂另有未裝相機時即可保留的走線通道。

## SO-ARM 102

Copyright (c) 2026 Robonine · [roboninecom/SO-ARM102](https://github.com/roboninecom/SO-ARM102/tree/ca29fb446ec1b61cd77f335f83d1ee6abdc58a71) · ca29fb446ec1b61cd77f335f83d1ee6abdc58a71

- [上游 NOTICE](01_inputs/102/NOTICE)與[授權範圍](01_inputs/102/LICENSING.md)保留原始設計脈絡。
- RB9 系列平行夾爪等製造設計源自硬體目錄，採用 [CERN Open Hardware Licence Version 2 – Permissive](01_inputs/102/HARDWARE-LICENSE.txt)。修改通知見下段。
- Robonine, SO-ARM 102, [原始專案](https://github.com/roboninecom/SO-ARM102), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。本套件保留的模擬資產為未修改的 so_arm_102.urdf，僅用於比對。另附 [CC BY 4.0 授權原文](01_inputs/102/DOCS-LICENSE.txt)及上游[軟體授權](01_inputs/102/SOFTWARE-LICENSE.txt)以對照不同檔案類型。此 URDF 描述上游模型，不能用來直接控制 UH02H。

**Modified hardware notice · 2026-12-15 / 2026-12-16**  
UH02H modifies the Robonine SO-ARM 102 parallel-gripper hardware. Changes include the SO-101 wrist interface, uncut 6 × 125 mm guides, the printed mounting and inner-ring seats for two 6 × 10 × 3 mm flanged bearings, an 18-tooth drive with four printed horn lugs and a central screw, rack retention, kit-fastener access, branched finger profiles, fit variants, wire clearance, printable orientation and PETG settings. The resulting UH02H gripper CAD, STL, assembly and manufacturing files are modified designs. The applicable CERN-OHL-P-2.0 notices accompany this package. The design is supplied without warranty of fitness or performance.

主要修改及衍生件見 [F50、F60 至 F65 的製造資料](04_cad/STEP/)、[夾爪組立檔](04_cad/UH02H_ParallelTool.step)及 [3MF 專案](05_bambu/)。設計尺寸與試配變更可在 [gripper.py](src/gripper.py)、[adaptations.py](src/adaptations.py)、[variants.py](src/variants.py)及相依程式中查閱。工具、試重塊、驗收表與機構推演屬本次試製流程。

## 檢視器和工具

- 三維本機檢視使用 three.js r169，Copyright © 2010–2024 three.js authors。[MIT 授權全文](src/vendor/THREE-LICENSE.txt)與[套件來源](src/vendor/provenance.json)一併保留。其餘程式版本見 [requirements.txt](src/requirements.txt)。
- Bambu Studio 的切片結果、使用者指定的列印條件和 CAD 產生的示意圖供本案重建與核對。套件不含 Bambu Studio 安裝程式、商用字型檔、控制韌體或可直接執行的列印工作。
- [本機來源識別](01_inputs/source_inventory.json)只保留既有專案的相對檔名、物件摘要及指紋。完整舊專案和個人目錄不含在內。按 [重建說明](src/README.md)可用自己的原檔重新核對。

運動表與數值分析均以本版幾何及明列假設為準。夾持可靠度、線材疲勞、零件公差和電源相容性仍需實物驗證。
