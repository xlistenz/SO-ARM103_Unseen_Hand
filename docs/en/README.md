# SO-ARM103 · Unseen Hand

**English** · [繁體中文](../zh-TW/README.md) · [हिन्दी](../hi/README.md) · [Español](../es/README.md) · [Français](../fr/README.md) · [العربية](../ar/README.md) · [বাংলা](../bn/README.md) · [Русский](../ru/README.md) · [Português](../pt/README.md) · [Bahasa Indonesia](../id/README.md) · [日本語](../ja/README.md)

**3D assembly and wiring** · [Leader · 21 steps](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=en#L/prep) · [Follower · 32 steps](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=en#F/prep) · [Camera routing](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=en#F/camroute)

> **[v0.2.2 · F50I · B201](README.md#f50i)**　Use **03 v0.2.2** with 01, 02 and 04 from v0.2.1. It includes one F50I in place of F50. If you already printed the earlier orange set, print just F50I for the upgrade. Skip the old motor clip. Earlier drawings show F50.
>
> [v0.2.1 · L10 / F10](../../print/v0.2.1/README.md) · [01 Purple](../../print/v0.2.1/01_Leader_Purple_X1C_PETG_04_UH02H.3mf) · [03 Orange](../../print/v0.2.2/03_Follower_Orange_X1C_PETG_04_UH02H.3mf) · [L10](../../print/v0.2.1/reprint/L10_Leader_Purple_X1C_PETG.3mf) · [F10](../../print/v0.2.1/reprint/F10_Follower_Orange_X1C_PETG.3mf)

[Assembly and tests](BUILD.md) · [Parts catalogue](PARTS.md) · [Interactive checklist](../../print/v0.2.2/Checklist.html#en) · [Illustrated guide](../../engineering/Guide_zh-TW.pdf)

<a id="f50i"></a>

## F50I · One-piece gripper carrier with B201 camera mount

[Project page](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/?lang=en) · [Check F50I hole spacing](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/f50i/START.html?lang=en#checker) · [Installation in 3D](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/f50i/F50_B201_3D.html?lang=en#service) · [Guide in Traditional Chinese](../f50i/F50_B201_Guide_zh-Hant.pdf)

**[Full orange project · 03](../../print/v0.2.2/03_Follower_Orange_X1C_PETG_04_UH02H.3mf)** · [F50I only](../f50i/print/F50I_Orange_B201_X1C_PETG.3mf) · [Fit card · 1:1](../f50i/F50I_Fit_1to1.pdf) · [Optional test piece](../f50i/optional_fit/TEST_ONLY_B201_M2p5.3mf)

| ![One-piece gripper carrier with B201 camera mount](../f50i/images/hero_1800.png) | ![B201 · M2.5 × 9 mm](../f50i/images/standoffs_1600.png) |
|---|---|

Measure both spacings between the inner holes on the 38 × 38 × 1.5 mm B201 (IMX291) board. The pattern must be square, 27.8–29.2 mm per side. The 28 mm estimate comes from a photo. Physical fit is untested.

1. Disconnect power and USB. Mount F50I on J5, fit F6 and F61, then **install F60 before the camera** so the frame clears the lens.
2. On the bench, face the lens toward you. Use two of four M2.5 × 5 mm screws from the front to attach two 9 mm M2.5 female–female brass standoffs behind the top-left and bottom-right inner holes.
3. Slide the camera down the slope with the standoffs about 2 mm clear of the surface. Align the slots, seat the posts and fit the other two screws from behind. Check plug clearance and route USB through the central window to F52, leaving slack at the wrist.

Guide the **leader** by hand and squeeze the trigger. The **follower** is designed to mirror the pose and move two parallel fingers on a pair of steel rods. The branching PETG frame leaves the joints accessible, while 24 removable covers hide the servo wiring and reserve a separate path to a wrist camera.

![Front view · SO-ARM103 · UH02H J](../../engineering/06_design/colors/J_cover.png)

The purple and green leader carries the grip and trigger. The orange and red follower carries the parallel gripper.　[**Gallery · 18 PNG**](GALLERY.md)

**[Build and test a pair](BUILD.md)** · [Bill of materials](../../engineering/01_inputs/BOM.csv) · [Open the CAD](../../print/v0.2.2/README.md) · [Design source](../../engineering/src/) · [Contribute](../../CONTRIBUTING.md)

> **Digital prototype · UH02H · colourway J.** CAD, slicing and selected motion paths have been checked digitally. Physical assembly, grip, fatigue life and the **100 g** payload goal remain unverified. Avoid full extension even when empty. Confirm the leader's supply voltage before applying power. This release contains mechanical designs and offline simulations. Firmware and motor control are separate work.

## Start here

**[Workshop kit · 141 MB · v0.2.0](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/UnseenHand_J_Workshop.zip)**　·　[Full engineering archive · 738 MB · v0.2.0](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/UnseenHand_UH02H_J_Full.zip)　·　[Checksums](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/SHA256SUMS.txt)

> The v0.2.0 archives still contain the original 01 and 03. Use the updated projects linked above.

[00 · Fit samples](../../engineering/05_bambu/colors/Trials/00_Calibration_X1C_PETG_04_UH02H.3mf)　·　[A4 · PDF](../../workshop/FieldCard_zh-TW.pdf)　·　[3D · v0.2.2](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/Service.html#F50I)

- **Building one pair?** Extract the workshop kit and open `J_Print/START.html`. Try project **00** first. For 01–04, use the table below in place of the archived print files. Print each project once.
- **Studying the design?** Extract the full archive and open `v02/START.html`. In a clone, start at [engineering/START.html](../../engineering/START.html). Open the downloaded HTML files locally in a current browser with WebGL 2. GitHub's file preview displays the source.
- **Checking a part?** Open [the J parts viewer](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/Service.html) locally. Search a code such as `F52`, inspect its plate and slide the cover along its removal path. Export the JSON before closing. The [two-sided A4 field card](../../workshop/FieldCard_zh-TW.pdf) has separate PDF checkboxes.

The original drawings, PDFs and engineering interfaces use Traditional Chinese. The translated guides and parts catalogues share the identifiers on the drawings. `L` and `F` at the beginning identify leader and follower. At the end they identify a side, as in `F62L` and `F62R`. `BUS` identifies servo cables and `CAM` the camera route.

## Four single-colour print projects

| Bambu Studio project | Printed parts | Pieces | Plates | PETG | Time |
|---|---|---:|---:|---:|---:|
| [01 Purple](../../print/v0.2.1/01_Leader_Purple_X1C_PETG_04_UH02H.3mf) | Leader frame, wrist, handle base and trigger | 11 | 2 | 442.50 g | 44 h 08 |
| [02 Green](../../print/v0.2.1/02_Leader_Green_X1C_PETG_04_UH02H.3mf) | Grip L51 and eight covers | 9 | 2 | 61.55 g | 7 h 16 |
| [03 Orange](../../print/v0.2.2/03_Follower_Orange_X1C_PETG_04_UH02H.3mf) | Follower frame, wrist, gripper frame and drive · F50I | 18 | 4 | 469.53 g | 48 h 41 |
| [04 Red](../../print/v0.2.1/04_Follower_Red_X1C_PETG_04_UH02H.3mf) | Two sliding fingers and sixteen covers | 18 | 2 | 74.72 g | 13 h 11 |
| **Total** | **One pair** | **56** | **10** | **1,048.30 g** | **113 h 15** |

Estimates include brims and supports. Allow extra for the [fit samples](../../engineering/05_bambu/colors/Trials/00_Calibration_X1C_PETG_04_UH02H.3mf), gauges and repeat prints. The projects target an X1 Carbon with a 0.4 mm nozzle, textured PEI and Generic PETG. No AMS is needed. Keep the object overrides and plate orientations. Check [the plate list](../../print/v0.2.2/checks/parts.csv) before printing. Plate numbers restart in each project.

## What changed

The design uses the joint layout and teaching arrangement of [TheRobotStudio's SO-101](https://github.com/TheRobotStudio/SO-ARM100) and adapts the parallel gripper from [Robonine's SO-102](https://github.com/roboninecom/SO-ARM102). It is an independent design. The reference hardware is **one SO-ARM101 Pro Kit**, two uncut **Ø6 × 125 mm** rods and two **MF106 6 × 10 × 3 mm** flanged bearings. Verify the actual fastener assortment, servo variants and cable lengths before printing.

- **Frame.** Sixteen volumetric optimization runs informed the branches of four long links. Rounded solids were rebuilt around joint interfaces, fastener access and cable channels. The grip, trigger and fingers use complementary open profiles. Explore [the density fields](../../engineering/06_design/Topology.html) and [the shape generators](../../engineering/src/grove.py).
- **Parallel motion.** An 18-tooth pinion drives two opposing racks. Both fingers ride on both rods. The two bearings back the racks. The model spans **0–84 mm**, with operating margins to be set during commissioning. See [the gripper STEP](../f50i/reference/SO103_F50I_Gripper_40mm.step).
- **Wiring.** Across [840 paired views](../../engineering/06_design/conceal/paths.html), the extended covers reduced projected visible servo-wire area by **44.1%** against the short covers, or **40.9%** with the camera route included. These estimates exclude connectors, shadows and mutual occlusion. Exposed service loops allow joint motion. Source the camera, cable, standoffs and screws separately.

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
