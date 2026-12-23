# SO-ARM103 · Unseen Hand — Assembly and tests

**English** · [繁體中文](../zh-TW/BUILD.md) · [हिन्दी](../hi/BUILD.md) · [Español](../es/BUILD.md) · [Français](../fr/BUILD.md) · [العربية](../ar/BUILD.md) · [বাংলা](../bn/BUILD.md) · [Русский](../ru/BUILD.md) · [Português](../pt/BUILD.md) · [Bahasa Indonesia](../id/BUILD.md) · [日本語](../ja/BUILD.md)

**3D assembly and wiring** · [Leader · 21 steps](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=en#L/prep) · [Follower · 32 steps](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=en#F/prep) · [Camera routing](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=en#F/camroute)

> **[v0.2.2 · F50I · B201](README.md#f50i)**　Use **03 v0.2.2** with 01, 02 and 04 from v0.2.1. It includes one F50I in place of F50. If you already printed the earlier orange set, print just F50I for the upgrade. Skip the old motor clip. Earlier drawings show F50.
>
> [v0.2.1 · L10 / F10](../../print/v0.2.1/README.md) · [01 Purple](../../print/v0.2.1/01_Leader_Purple_X1C_PETG_04_UH02H.3mf) · [03 Orange](../../print/v0.2.2/03_Follower_Orange_X1C_PETG_04_UH02H.3mf) · [L10](../../print/v0.2.1/reprint/L10_Leader_Purple_X1C_PETG.3mf) · [F10](../../print/v0.2.1/reprint/F10_Follower_Orange_X1C_PETG.3mf)

[Overview](README.md) · [Parts catalogue](PARTS.md) · [Interactive checklist](../../print/v0.2.2/Checklist.html#en) · [Illustrated guide](../../engineering/Guide_zh-TW.pdf)

## F50I · [One-piece gripper carrier with B201 camera mount](README.md#f50i)

Disconnect power and USB. Mount F50I on J5, fit F6 and F61, then **install F60 before the camera** so the frame clears the lens.

Keep the wrist separate from J4. Leave J5 and F6 unplugged while sliding F6 in from the +X side. Fit the four rear PA2 × 6 screws in order, 41 and 48 first, then 47 and 46 through the F40 service holes. Connect J5 before closing the wrist.

[Project page](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/?lang=en) · [Check F50I hole spacing](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/f50i/START.html?lang=en#checker) · [Installation in 3D](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/f50i/F50_B201_3D.html?lang=en#service) · [Guide in Traditional Chinese](../f50i/F50_B201_Guide_zh-Hant.pdf)

[Overview](README.md) · [Illustrated production guide](../../engineering/Guide_zh-TW.pdf) · [Fit and acceptance form](../../engineering/Fit_Check.html)

This guide describes the **UH02H** mechanical revision and the **J** colour split. The naming of the optional J016 covers refers to the latch geometry. Part numbers stay the same between views and across languages. Original engineering interfaces and drawings are in Traditional Chinese. Use pages 7–10 for the colour split, section C for the arms, D for the gripper, pages 45–67 for cable service and pages 104–105 for slicing and torque.

**[Workshop kit · 141 MB · v0.2.0](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/UnseenHand_J_Workshop.zip)**　·　[Full engineering archive · 738 MB · v0.2.0](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/UnseenHand_UH02H_J_Full.zip)　·　[Checksums](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/SHA256SUMS.txt)

> The v0.2.0 archives still contain the original 01 and 03. Use the updated projects linked above.

[00 · Fit samples](../../engineering/05_bambu/colors/Trials/00_Calibration_X1C_PETG_04_UH02H.3mf)　·　[A4 · PDF](../../workshop/FieldCard_zh-TW.pdf)　·　[3D · HTML](../../workshop/Service.html)

## 1. Inventory and power

Use the [Pro Kit listing](https://robotkingdom.com.tw/product/so-arm101-ai-arm-kit-pro-3d/) as a purchasing reference. Check delivered items individually against [the BOM](../../engineering/01_inputs/BOM.csv) and [fastener map](../../engineering/01_inputs/Fasteners.csv). Quantities below are the design requirements. Kit bundles may vary.

| Group | Required hardware |
|---|---|
| Leader | STS3215-C044 on L1 and L3, C001 on L2, C046 on L4–L6 |
| Follower | Six STS3215-C018, F1–F6 |
| Fixtures and connections | Two XIAO servo boards, four desk clamps, two USB-C data leads, DC leads and the kit supplies, twelve three-wire servo leads |
| Servo interfaces | Twelve drive horns and eight rear disks, the latter for J1–J4 on both arms |
| Fasteners | 90 low-head M3 × 6 and 60 PA2 × 6 self-tapping screws, including centre screws in the total |
| Additional hardware for the follower | Two uncut Ø6 × 125 mm rods and two MF106 flanged bearings, 6 mm bore × 10 mm body OD × 3 mm width |

**Keep power and USB disconnected for assembly.** The kit lists a 5 V adapter alongside 7.4 V leader servos. The [C001 manufacturer specification](https://ftservo.github.io/ftservo-wiki/products/models/st-3215-c001/main/) gives a 6–7.4 V operating range. Confirm the supplied board, servo labels, polarity, connection and permitted voltage with the vendor. Never connect the follower's 12 V supply to the leader. Source the optional camera, cable, standoffs and screws separately.

## 2. Prove the fits on your printer

1. Open the entire [00 sample project](../../engineering/05_bambu/colors/Trials/00_Calibration_X1C_PETG_04_UH02H.3mf) in Bambu Studio. Start with 00A fits, then 00B drive and 00C branches. All 28 samples together add an estimated 97.78 g and 14 h 53 min over three plates. Repeat relevant samples with the actual filament used for each interface.
2. The saved profile uses Generic PETG, X1 Carbon, 0.4 mm nozzle, textured PEI, 255 °C nozzle, 70 °C bed, 0.20 mm first layer, flow ratio 0.95 and a 10 mm³/s volumetric limit. See [project settings](../../engineering/05_bambu/saved_parameters.json) and [per-part overrides](../../engineering/05_bambu/process_by_part.csv). Check material guidance, drying, calibration, orientation, support interfaces and thin branches in the preview.
3. Let samples cool before measuring. Test sliding clearance on both rods, Q05 for clip whitening, Q06/Q07/Q10 for bearings and Q08 for simultaneous engagement of all four pinion lugs. Measure the flange. The design assumes **11.2 mm OD and 0.60 mm thickness** in addition to the specified bearing body.
4. The standard H latch projects 0.21 mm per side. If cleaned Q12/Q13 remain too tight, test the VJ short sample from [fit options](../../engineering/05_bambu/options/). Only after a successful fit, substitute the affected [J016 covers](../../engineering/05_bambu/colors/J016/) with 0.16 mm projection. Use one cover per location.
5. Print 01–04 only once. With a 10% reserve, budget 487 g purple, 68 g green, 517 g orange and 83 g red, excluding samples and tools. Inspect [support paths](../../engineering/Supports.html), especially behind the long links and around L02/F02. Clear every groove. Avoid cutting through a thin rib or latch.

## 3. Assemble the arms

<p align="center">
  <img src="../../engineering/06_design/colors/J_L1.png" width="46%" alt="Leader">
  <img src="../../engineering/06_design/colors/J_F1.png" width="46%" alt="Follower">
</p>

Use the [assembly viewer](../../engineering/UnseenHand.html) and [actual-size reference](../../engineering/Parts_1to1_zh-TW.pdf) together. Print [templates](../../engineering/Templates_1to1_zh-TW.pdf) at 100% and measure the scale bar. Drawing step numbers are distinct from printed part IDs.

1. Separate the L and F groups. Reserve 46 M3 and 29 PA2 for the leader, 44 M3 and 31 PA2 for the follower. Match each screw to its location and check its head clearance and available thread depth.
2. Identify the 00 base, 01 support and 02 board plate. Keep the board ports accessible and use two clamps per arm on a secure desk edge. Verify cable exit clearance before closing the base.
3. Check the drive horn and rear disk sides at each joint. Follow 10 turntable, 11 shoulder, 20 upper arm, 30 forearm, 31 wrist bracket and 40 roll mount in the illustrated sequence. Support the free section while seating a joint. Check that the rear disks turn freely.
4. **Connect both J5 plugs before closing the wrist.** Install L50, L51 and L60 on the leader and check the trigger through its free travel. Prepare the F50I carrier and follower drive separately.

## 4. Set up the parallel gripper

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

_The assembly illustrations use reference colours. Follow the J plate list for printing._

Use the local gripper coordinate system G, [assembly sequence](../../engineering/02_mechanism/assembly_sequence.json), [gauges](../../engineering/05_bambu/tools/) and section D. Looking through the back window reverses the apparent left and right.

1. Finish the four rear F50I screws. Seat the F6 horn and align the four lugs of F61 with the horn holes. Check simultaneous contact and a flush face before fitting the single M3 × 6 centre screw. Stop if a lug rocks, the screw bottoms out or the gear tilts. The [load-sharing study](../../engineering/03_analysis/grip/sharing/) shows that uneven contact can overload a lug.
2. Fit both MF106 bearings to F60 with flanges facing F65. Each printed washer must bear on the inner ring alone. Use one M3 × 6 per washer and verify that the outer ring still turns. These bearings support the racks.
3. Pass each full rod through both F62 sliders at 32 mm spacing. Check smooth motion outside the frame. At 74 mm opening, insert T74 from the fingertips with the ribs towards the racks. Insert F63 through the rear, teeth toward the centre. Offset each rack inward 0.84 mm. Leave both pins out.
4. Support both rods and seat all four ends evenly. Withdraw T74 toward the fingertips while maintaining 74 mm. Slide the racks outward to their shoulders. Feed each F64 narrow end first through the rear window and matching hole. If blocked, recheck seating.
5. Centre the opening with T82, 41 mm per side. Keep the screw access clear. Engage F61 with both racks at once. Confirm encoder travel at both ends and fasten the front with three PA2 × 6 screws. Remove all gauges. The 82 mm setup dimension leaves some room below the 84 mm geometric maximum. Set actual soft limits from measurements.

## 5. Route the cables

Open [the J service viewer](../../workshop/Service.html) and compare [flexible lengths](../../engineering/01_inputs/BUS_lengths.csv). Measure the flexible section between connector exits. A nominal 150 mm lead on segment 34 needs about 145.6 mm in the model. Do not include rigid plug length.

| Route | Base to wrist cover IDs |
|---|---|
| Leader BUS | L03, L04, L23, L22, L33, L32, L42, L43 |
| Follower BUS | F03, F04, F23, F22, F33, F32, F42, F43 |
| Follower CAM | F05, F13, F25, F24, F35, F34, F41, F52 |

Lay cables in from the side. Leave slack at the rotating base, shoulder, elbow and wrist. The assumed envelopes are Ø3.2 mm for BUS and Ø4 mm for CAM. The camera path is approximately 684 mm before real connectors and end allowances. Leave F13 free to slide. Remove F52 before F41 when servicing the camera lead. Release the latches before moving a cover. F43 lifts slightly and retreats diagonally toward the elbow to clear segment 56b. Check each cover after ten service cycles.

## 6. Commission conservatively

- First check for pinched wires, whitening, loose covers, misaligned racks and uneven engagement with the system disconnected. Stop at binding or cracking. Never force a locked joint.
- A separate controller must establish servo IDs, zero positions, directions, joint limits and trigger mapping. With confirmed power, test short slow motions unloaded, without a camera. Proceed to 50 g and then 100 g only after each stage passes. Record current, temperature, deflection, slip and repeatability in [the acceptance form](../../engineering/Fit_Check.html).
- The 160 mm desktop example with 100 g predicts peak demands of 0.736 and 0.786 N·m at J2 and J3 including allowance. At the 482.8 mm geometric limit the model predicts 1.423 N·m even empty, above the [C018 rating](https://ftservo.github.io/ftservo-wiki/en/products/models/st-3215-c018/main/) of about 0.981 N·m. Avoid full extension. A 30 g camera and 15 g lead reduce the number of example cases passing the torque screen from 18 to 8 out of 18. Recalculate before changing loads.

## 7. Reproduce and improve

Run `python -B engineering/src/verify.py` on the unchanged checkout. The [rebuild instructions](../../engineering/src/README.md) describe CAD regeneration, independent slicing and numerical checks. The [URDF notes](../../engineering/04_cad/kinematics/README.md) cover units and jaw mimic joints. The models omit motor control, contacts and dynamics. Submit the affected IDs, measured dimensions, print configuration and before/after checks with each [contribution](../../CONTRIBUTING.md).

![Cable covers · BUS / CAM](../../workshop/cable-map.png)

[Overview](README.md) · [Parts catalogue](PARTS.md) · [Interactive checklist](../../print/v0.2.2/Checklist.html#en) · [Illustrated guide](../../engineering/Guide_zh-TW.pdf)
