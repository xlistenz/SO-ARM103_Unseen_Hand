# Reproducing UH02H

> **[Print revision v0.2.2](../print/v0.2.2/README.md)** replaces F50 with the F50I carrier for the B201 camera on plate 3 of project 03. Use [01, 02 and 04 from v0.2.1](../print/v0.2.1/README.md) with [03 Orange from v0.2.2](../print/v0.2.2/03_Follower_Orange_X1C_PETG_04_UH02H.3mf). Both repaired turret ribs are retained. The v0.2.1 combined project still contains the original F50.

Use the [F50I STEP](f50i/cad/F50I_Orange_B201.step) and [print mesh](f50i/stl/F50I_Orange_B201.stl) for the new carrier. If the other parts are complete, print [one F50I](f50i/print/F50I_Orange_B201_X1C_PETG.3mf). Fit F60 before mounting the camera. The archived v0.2.0 assemblies, motion studies and load estimates below describe the original geometry. They do not validate the camera installation.

[Project](../README.md) · [Build a pair](en/BUILD.md) · [Detailed reconstruction notes in Traditional Chinese](../engineering/src/README.md) · [Release checksums](SHA256SUMS.txt)

## Which directory is which?

| Location | Purpose |
|---|---|
| [engineering](../engineering/) | Byte-preserved contents of the full engineering ZIP's `v02/` directory. The release includes the original engineering snapshot and SHA-256 manifest. |
| [engineering/01_inputs](../engineering/01_inputs/) | 42 pinned upstream files, source inventory, kit BOM, per-hole fasteners and cable lengths. The personal reference projects listed by relative name are optional and are not distributed. |
| [engineering/02_mechanism](../engineering/02_mechanism/) | Frames, assembly sequence, sampling data, service paths and collision checks. |
| [engineering/03_analysis](../engineering/03_analysis/) | Optimization histories, finite-element comparisons, contact assumptions, mass, load cases and reach. |
| [engineering/04_cad](../engineering/04_cad/) | STEP assemblies, component solids, print meshes, URDF and OBJ, sections, installation and service views. |
| [engineering/05_bambu](../engineering/05_bambu/) | Formal J projects in `colors/`, calibration, alternative fits, tooling, original reference jobs and slicing results. |
| [engineering/06_design](../engineering/06_design/) | Selection studies, cable concealment comparisons and the design gallery. A–M are alternatives. The chosen colour split is J on both arms. |
| [engineering/src](../engineering/src/) | Editable model generators, analysis, export, visualisation and verification tools. |
| [workshop](../workshop/) | Additional J service viewer, field card, cable map, multilingual checklist and sources. These are independent of the historical engineering manifest. |

## Get a clean copy

Download the full engineering archive for a frozen snapshot, or clone the project. Windows users should choose a short checkout path. The repository contains large STEP assemblies and embedded offline viewers. It does not require Git LFS. Avoid line-ending conversion of the frozen snapshot. The root attributes preserve it in Git.

~~~sh
git clone --depth 1 --branch main https://github.com/xlistenz/SO-ARM103_Unseen_Hand.git SO103
cd SO103
python -B tools/check_publication.py
python -B engineering/src/verify.py
~~~

The checks use the standard library with Python 3.12. Run without optimization. On a direct engineering archive, change to `v02/` and run `python -B src/verify.py`. The optional `--zip` check accepts the original `UnseenHand_UH02H_J_Full.zip`, which has a different layout from GitHub's automatic source archive. The optional `--originals` argument requires the separate 17-file reference inventory. The public verification omits that check. [QA.json](../engineering/QA.json) records the reference run.

### What the totals mean

- **56** refers to the installed printed pieces in four standard projects on ten plates.
- **108** counts the same 56, the 28 samples and the 24 optional replacement covers. Seven colour projects occupy 16 plates when all of these jobs are counted.
- **143** covers the engineering test set, including other fit variants, tools and fixtures. The six reference jobs cover 32 plates. Printing them in addition to the four standard colour projects duplicates the primary parts.
- The J projects and the original technical jobs use different plate numbering. [inventory.csv](../engineering/05_bambu/colors/inventory.csv) maps the two. Project plate mass includes auxiliary material. [Installed mass](../engineering/03_analysis/colours/print_mass.csv) excludes it. All reported print masses are estimates.

## Edit and rebuild

The reference environment was Windows, Python 3.12.14 x64 and Bambu Studio 02.08.02.61. Change the executable path to your own installation. The CAD and slicing dependencies are substantially larger than the verification dependencies. Use a separate environment and build directory. These examples start in the repository root in PowerShell.

~~~powershell
Set-Location engineering
$envRoot = Join-Path $env:LOCALAPPDATA 'SO103-dev'
py -3.12 -m venv "$envRoot/venv"
$python = Join-Path $envRoot 'venv/Scripts/python.exe'
& $python -m pip install -r src/requirements.txt
$env:PYTHONIOENCODING = 'utf-8'
$env:OPENBLAS_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '4'
$env:BAMBU_CLI = 'C:\Program Files\Bambu Studio\bambu-studio.exe'
$run = Join-Path $envRoot ('build-' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
& $python src/reproduce.py $run --bambu $env:BAMBU_CLI
& $python src/compare_builds.py $run
~~~

[reproduce.py](../engineering/src/reproduce.py) takes the pinned models, sixteen density snapshots and thirty cable interpolation archives into a new work directory. It rebuilds the main geometry and reference projects. Use `--through model` for the preliminary model stage or `--through main` to reach the primary slicer job. Inspect `cache/reproduction.json` and the per-stage logs before resuming a failed stage. The full process does not automatically regenerate every analysis, colour split, page or PDF. The [comparison report](../engineering/04_cad/production_rebuild.json) describes discrete surface checks in both directions. Different triangulations and slicer scheduling can change byte content.

Run an independent reslice of the seven existing J jobs from the unchanged `engineering/` folder with the same environment. Use a fresh output directory.

~~~powershell
$check = Join-Path $envRoot ('reslice-' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
& $python src/reslice_colors.py $check
~~~

For a changed design follow section 7 of the [full procedure](../engineering/src/README.md) in the regenerated workspace. Keep the base-job cache. [duotone.py](../engineering/src/duotone.py) maps objects to four single-material jobs, preserves transforms and modifiers, then runs Bambu Studio to save and reopen. [selection.json](../engineering/src/selection.json) selects the colour scheme. The standard latch is H even though the colour layout is J. Use [compare_heights.py](../engineering/src/compare_heights.py) to check body layers separately from supports, and recompute [colour mass and torque](../engineering/src/hue_loads.py). A successful slice alone establishes no physical load rating.

## Model entry points

| Change | Entry points and dependent tests |
|---|---|
| Joint axes and assembly | [frames.py](../engineering/src/frames.py), [rig.py](../engineering/src/rig.py), [servo.py](../engineering/src/servo.py), [fixings.py](../engineering/src/fixings.py). Check fasteners, plug access, service sweeps and cable travel. |
| External form | [grove.py](../engineering/src/grove.py), [sapwood.py](../engineering/src/sapwood.py), [leaf.py](../engineering/src/leaf.py) and [finish.py](../engineering/src/finish.py). Chosen long-link variants are F20 CX, L20 C5, F30 CK, L30 CY. The four load-bearing shapes were rebuilt from design studies. The grip, trigger and jaw details are separately modelled. |
| Density fields | [volume](../engineering/03_analysis/volume/) includes 16 three-dimensional studies with 2,234 iterations. Use [repeat_volume.py](../engineering/src/repeat_volume.py) and compare [repeatability](../engineering/03_analysis/volume/repeatability.json). Retest final rebuilt solids. |
| Gripper | [gripper.py](../engineering/src/gripper.py), [variants.py](../engineering/src/variants.py), [coupons.py](../engineering/src/coupons.py), [jig.py](../engineering/src/jig.py). Retest both rods, both racks and all four pinion lugs. |
| Cable or cover | [harness.py](../engineering/src/harness.py), [channel.py](../engineering/src/channel.py), [loftwire.py](../engineering/src/loftwire.py), [soft_lids.py](../engineering/src/soft_lids.py). Regenerate path data if cable length, channel, exit or joint range changes. Check removability, not only the closed position. |

### Coordinates and motion

Use millimetres for CAD, metres and radians for URDF. Each table origin sits beneath J1, +X points forward and +Z points up. Use separate namespaces for the two arms. In the example layout the leader origin is 0.500 m along the follower's +Y. In the follower URDF the pinion angle is measured from a 40 mm opening. With pitch 2.512 mm and 18 teeth the pitch radius is about 7.19635 mm. For angle θ in radians the ideal opening in mm is `40 + 2 × 7.19635 × θ`. On the leader, the sixth joint represents the trigger. No physical trigger calibration or controller mapping is supplied.

The [URDF replay](../engineering/04_cad/kinematics/verification.json) checks 31,690 pose pairs. The geometry omits flexible leads, clamps, inertial and contact models, and control. The [motion viewer](../engineering/UnseenHand.html) includes additional cable geometry. A collision-free sample gives no guarantee between samples.

### Reading the limits

[Nominal torque examples](../engineering/03_analysis/colours/torque.csv) include ten 100 g paths and eight paths with two test blocks. All 18 pass the modelled nominal torque screen. A 5% increase in printed mass leaves 16, and a 30 g camera plus 15 g lead leaves eight under the separate camera assumption. These are distinct scenarios. The [full report](../engineering/STATUS.md) also flags failed load cases, local peaks in flexible clips and load sharing at F61. Neither a reduced cable projection nor a successful static calculation substitutes for physical tests. Do not use the full reach as a nominal operating radius.

## Contributing measurements

Report both the observed dimensions and the measurement method. Include the exact project and local plate, nozzle, filament, build orientation, fastener type and any prior disassembly. Distinguish support waste from installed weight. Attach only data suitable for public sharing. See [contribution guidelines](../CONTRIBUTING.md).
