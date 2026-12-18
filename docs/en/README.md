# SO-ARM103 · Unseen Hand

**English** · [繁體中文](../zh-TW/README.md) · [हिन्दी](../hi/README.md) · [Español](../es/README.md) · [Français](../fr/README.md) · [العربية](../ar/README.md) · [বাংলা](../bn/README.md) · [Русский](../ru/README.md) · [Português](../pt/README.md) · [Bahasa Indonesia](../id/README.md) · [日本語](../ja/README.md)

> **[v0.2.1 · L10 / F10](../../print/v0.2.1/README.md)**　The centre rib now joins the lower rail on both turrets. Replace 01 and 03 from the v0.2.0 archives before printing. Already printed the rest? Use the two single-part files.
>
> [01 Purple](../../print/v0.2.1/01_Leader_Purple_X1C_PETG_04_UH02H.3mf) · [03 Orange](../../print/v0.2.1/03_Follower_Orange_X1C_PETG_04_UH02H.3mf) · [L10](../../print/v0.2.1/reprint/L10_Leader_Purple_X1C_PETG.3mf) · [F10](../../print/v0.2.1/reprint/F10_Follower_Orange_X1C_PETG.3mf)

[Assembly and tests](BUILD.md) · [Parts catalogue](PARTS.md) · [Interactive checklist](../../print/v0.2.1/Checklist.html#en) · [Illustrated guide](../../engineering/Guide_zh-TW.pdf)

Guide the **leader** by hand and squeeze the trigger. The **follower** is designed to mirror the pose and move two parallel fingers on a pair of steel rods. The branching PETG frame leaves the joints accessible, while 24 removable covers hide the servo wiring and reserve a separate path to a wrist camera.

![Front view · SO-ARM103 · UH02H J](../../engineering/06_design/colors/J_cover.png)

The purple and green leader carries the grip and trigger. The orange and red follower carries the parallel gripper.　[**Gallery · 18 PNG**](GALLERY.md)

**[Build and test a pair](BUILD.md)** · [Bill of materials](../../engineering/01_inputs/BOM.csv) · [Open the CAD](../../print/v0.2.1/README.md) · [Design source](../../engineering/src/) · [Contribute](../../CONTRIBUTING.md)

> **Digital prototype · UH02H · colourway J.** CAD, slicing and selected motion paths have been checked digitally. Physical assembly, grip, fatigue life and the **100 g** payload goal remain unverified. Avoid full extension even when empty. Confirm the leader's supply voltage before applying power. This release contains mechanical designs and offline simulations. Firmware and motor control are separate work.

## Start here

**[Workshop kit · 141 MB · v0.2.0](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/UnseenHand_J_Workshop.zip)**　·　[Full engineering archive · 738 MB · v0.2.0](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/UnseenHand_UH02H_J_Full.zip)　·　[Checksums](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/SHA256SUMS.txt)

[00 · Fit samples](../../engineering/05_bambu/colors/Trials/00_Calibration_X1C_PETG_04_UH02H.3mf)　·　[A4 · PDF](../../workshop/FieldCard_zh-TW.pdf)　·　[3D · HTML](../../workshop/Service.html)

- **Building one pair?** Extract the workshop kit and open `J_Print/START.html`. Try project **00** first. Then print the four numbered colour projects once each. The full archive contains the same parts and additional engineering data.
- **Studying the design?** Extract the full archive and open `v02/START.html`. In a clone, start at [engineering/START.html](../../engineering/START.html). Open the downloaded HTML files locally in a current browser with WebGL 2. GitHub's file preview displays the source.
- **Checking a part?** Open [the J parts viewer](../../workshop/Service.html) locally. Search a code such as `F52`, inspect its plate and slide the cover along its removal path. Export the JSON before closing. The [two-sided A4 field card](../../workshop/FieldCard_zh-TW.pdf) has separate PDF checkboxes.

The original drawings, PDFs and engineering interfaces use Traditional Chinese. The translated guides and parts catalogues share the identifiers on the drawings. `L` and `F` at the beginning identify leader and follower. At the end they identify a side, as in `F62L` and `F62R`. `BUS` identifies servo cables and `CAM` the camera route.

## Four single-colour print projects

| Bambu Studio project | Printed parts | Pieces | Plates | PETG | Time |
|---|---|---:|---:|---:|---:|
| [01 Purple](../../print/v0.2.1/01_Leader_Purple_X1C_PETG_04_UH02H.3mf) | Leader frame, wrist, handle base and trigger | 11 | 2 | 442.50 g | 44 h 08 |
| [02 Green](../../print/v0.2.1/02_Leader_Green_X1C_PETG_04_UH02H.3mf) | Grip L51 and eight covers | 9 | 2 | 61.55 g | 7 h 16 |
| [03 Orange](../../print/v0.2.1/03_Follower_Orange_X1C_PETG_04_UH02H.3mf) | Follower frame, wrist, gripper frame and drive | 18 | 4 | 465.86 g | 47 h 38 |
| [04 Red](../../print/v0.2.1/04_Follower_Red_X1C_PETG_04_UH02H.3mf) | Two sliding fingers and sixteen covers | 18 | 2 | 74.72 g | 13 h 11 |
| **Total** | **One pair** | **56** | **10** | **1,044.63 g** | **112 h 12** |

Estimates include brims and supports. Allow extra for the [fit samples](../../engineering/05_bambu/colors/Trials/00_Calibration_X1C_PETG_04_UH02H.3mf), gauges and repeat prints. The projects target an X1 Carbon with a 0.4 mm nozzle, textured PEI and Generic PETG. No AMS is needed. Keep the object overrides and plate orientations. Check [the plate list](../../print/v0.2.1/checks/parts.csv) before printing. Plate numbers restart in each project.

## What changed

The design uses the joint layout and teaching arrangement of [TheRobotStudio's SO-101](https://github.com/TheRobotStudio/SO-ARM100) and adapts the parallel gripper from [Robonine's SO-102](https://github.com/roboninecom/SO-ARM102). It is an independent design. The reference hardware is **one SO-ARM101 Pro Kit**, two uncut **Ø6 × 125 mm** rods and two **MF106 6 × 10 × 3 mm** flanged bearings. Verify the actual fastener assortment, servo variants and cable lengths before printing.

- **Frame.** Sixteen volumetric optimization runs informed the branches of four long links. Rounded solids were rebuilt around joint interfaces, fastener access and cable channels. The grip, trigger and fingers use complementary open profiles. Explore [the density fields](../../engineering/06_design/Topology.html) and [the shape generators](../../engineering/src/grove.py).
- **Parallel motion.** An 18-tooth pinion drives two opposing racks. Both fingers ride on both rods. The two bearings back the racks. The model spans **0–84 mm**, with operating margins to be set during commissioning. See [the gripper STEP](../../engineering/04_cad/UH02H_ParallelTool.step).
- **Wiring.** Across [840 paired views](../../engineering/06_design/conceal/paths.html), the extended covers reduced projected visible servo-wire area by **44.1%** against the short covers, or **40.9%** with the camera route included. These estimates exclude connectors, shadows and mutual occlusion. Exposed service loops allow joint motion. No camera or camera mount is supplied.

## Mechanisms and motion

These CAD views show the intended motion. The simulated grasps do not establish how much weight the physical gripper can hold.

| ![Open ribs on the L30 forearm](../images/j/02_Branch_frame.png) | ![Removable green cable covers](../images/j/04_Cable_covers.png) |
|---|---|
| **Open ribs on the L30 forearm**  <br>The ribs branch around the openings and merge into solid mounting points at both ends. | **Removable green cable covers**  <br>The covers lift away to expose the servo wiring. The loose loops let the joints turn. |
| ![Gripper drive, exploded view](../images/j/06_Parallel_gripper.png) | ![Simulated grip on block B1](../images/j/07_Grip_simulation.png) |
| **Gripper drive, exploded view**  <br>Pinion F61 moves the two racks in opposite directions. Both jaws slide on the same two rods. | **Simulated grip on block B1**  <br>The jaws close symmetrically across the 40 mm width of B1. The centre of the opening stays fixed. |
| ![Mirrored poses in simulation](../images/j/01_Teleoperation.png) | ![Simulated transfer over a low barrier](../images/j/08_Transfer_simulation.png) |
| **Mirrored poses in simulation**  <br>The purple arm sets the pose. The orange arm follows it while holding the blue block in the model. | **Simulated transfer over a low barrier**  <br>The 75 mm cube illustrates the clearance between the load and the barrier along the path. |

[Gallery · 18 PNG](GALLERY.md)

## Inspect and reproduce

| Task | Files |
|---|---|
| Edit solids | [Leader STEP](../../engineering/04_cad/UH02H_Leader.step) · [Follower STEP](../../engineering/04_cad/UH02H_Follower.step) · [Individual STEP](../../engineering/04_cad/STEP/) · [STL](../../engineering/04_cad/STL/) |
| Locate hardware | [Fasteners](../../engineering/01_inputs/Fasteners.csv) · [Cable lengths](../../engineering/01_inputs/BUS_lengths.csv) · [Assembly simulator](../../engineering/UnseenHand.html) |
| Check motion | [Leader URDF](../../engineering/04_cad/kinematics/UH02_Leader.urdf) · [Follower URDF](../../engineering/04_cad/kinematics/UH02_Follower.urdf) · [Torque data](../../engineering/03_analysis/colours/torque.csv) |
| Inspect print preparation | [Support sections](../../engineering/Supports.html) · [Stored settings](../../engineering/05_bambu/saved_parameters.json) · [Independent reslicing](../../engineering/05_bambu/colors/reslice_colors.json) |
| Audit the release | [Engineering report](../../engineering/QA.json) · [Reproduction guide](../../engineering/src/README.md) · [Release checks](../../engineering/src/verify.py) |

The URDFs support visualization and forward kinematics. Keep their mesh directory alongside them. For a read-only check of the engineering snapshot, run the following from the repository root with Python 3.12.

~~~sh
python -B engineering/src/verify.py
~~~

See [licence scope](../../LICENSING.md), [modifications and attribution](../../engineering/NOTICE.md) and [pinned upstream sources](../../engineering/01_inputs/upstream.json). Please include part codes, print conditions and measured results when [reporting issues](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/issues).

[Assembly and tests](BUILD.md) · [Parts catalogue](PARTS.md) · [Engineering](../../docs/ENGINEERING.md) · [GitHub Releases](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases) · [LICENSE](../../LICENSING.md)
