# SO-ARM103 | F50I gripper carrier with integral B201 camera platform

**Modification record · 2026-12-23 · Revision 01**

This local design derives from the SO-ARM103 Unseen Hand UH02H follower at [revision cf82303b68d602a10ed0ac9bfd9c56fca89115f4](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/tree/cf82303b68d602a10ed0ac9bfd9c56fca89115f4). The source repository and previous print projects remain unchanged.

- F50I replaces F50. The included original [F50 design solid](../source/input/F50.step) supplies the wrist, drive and cable interfaces. The new single solid merges an inclined camera platform, screw recesses, service opening, rounded root and density-guided cutouts with that geometry.
- The reference assembly replaces only the original F50. The illustrated PCB, electronics, lens, standoffs and hardware are nominal reconstructions. No vendor camera solids, vendor photographs or manufacturer's assembly are redistributed.
- Hardware selection uses the [Waveshare UPS HAT (E) model](https://docs.waveshare.com/UPS-HAT-E/Resources-And-Documents). The retained 38 mm outline, 1.5 mm PCB and 16 mm by 25 mm lens follow the supplied dimensions. The inner 28 mm mounting pitch is an estimate. Verify the physical module.
- New engineering studies, a single editable PETG project, renders, an offline preview and assembly guide document the change. The original work's conditions and retained notices apply to the relevant materials. Relative paths inside original third-party notices refer to their source repositories.

## Sources and retained notices

| Component | Source and notice |
|---|---|
| SO-ARM103 and its engineering environment | [Licence map](SO-ARM103/LICENSING.md), [NOTICE](SO-ARM103/NOTICE), [Apache License 2.0](SO-ARM103/LICENSE) |
| TheRobotStudio SO-ARM101 references, including servo geometry | [Upstream snapshot](https://github.com/TheRobotStudio/SO-ARM100/tree/141aea7bcac2744d92998e30268c413202a56f96), [licence](SO-ARM101/LICENSE) |
| SO-ARM102 hardware by Robonine and contributors | [Upstream snapshot](https://github.com/roboninecom/SO-ARM102/tree/ca29fb446ec1b61cd77f335f83d1ee6abdc58a71), [NOTICE](SO-ARM102/NOTICE), [hardware terms](SO-ARM102/HARDWARE-LICENSE.txt), [CERN-OHL-P-2.0](SO-ARM102/CERN-OHL-P-2.0.txt), [licence map](SO-ARM102/LICENSING.md), [documentation terms](SO-ARM102/DOCS-LICENSE.txt) |
| Three.js r169 embedded in F50_B201_3D.html | [MIT licence](Three.js/THREE-LICENSE.txt), [provenance](Three.js/provenance.json) |

The [upstream input manifest](upstream.json) lists the parent project's pinned sources. Only the subset needed for reference and attribution is distributed here. Retain the component notices with combined assemblies and previews.
