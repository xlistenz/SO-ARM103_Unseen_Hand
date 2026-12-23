# Publication tools

## GitHub Pages

The [project site](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/) uses the static files in [site](../site/) and the same checked camera and print files as the repository. To build a local copy from the repository root, use Python 3.11 or later with NumPy in a fresh output directory.

~~~sh
python -B tools/check_publication.py
python -B tools/build_site.py ../unseen-hand-pages
python -m http.server 8000 --bind 127.0.0.1 --directory ../unseen-hand-pages
~~~

Open the local server in a browser. The build includes the 11-language homepage, all four colour projects, the fit samples, checklist, full mechanical parts viewer and F50I assembly and inspection pages. Use the generated directory as the root of the `gh-pages` branch, including `.nojekyll`. Building alone does not publish. The [parts viewer builder](site_service.py) reads the preserved workshop viewer and replaces the F50 carrier and both turret meshes for the website. The separate camera viewer includes the nominal board and fasteners.

> **[Print revision v0.2.2](../print/v0.2.2/README.md)** replaces F50 with F50I on plate 3 of project 03. Projects 01, 02 and 04 still come from [v0.2.1](../print/v0.2.1/README.md). Both turret repairs carry forward. The engineering tree and original workshop downloads retain the v0.2.0 geometry.

The documentation is organized by locale in [docs](../docs/). Each locale has an overview, a build and acceptance guide and a generated parts catalogue. The [root overview](../README.md) follows the English page with relative links adapted for the repository root.

## Interactive assembly and cable routing

The home page, both arms, the [F50I viewer](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/f50i/F50_B201_3D.html?lang=en#assembly) and the [fit check](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/f50i/START.html?lang=en#checker) share a [language selector](../site/locale.js). A valid `?lang=` in a shared URL takes precedence on entry. For unqualified links the selector uses the last saved choice, then the browser languages, then English. The URL fragment always identifies the arm and step, camera mode or checker. Browser storage is optional.

For translations, edit [controls, camera modes and fit guidance](../site/i18n/) plus the relevant lesson JSON under [assembly assets](../site/assembly/assets/). Traditional Chinese uses `lessons.json` and the original labels in `cables.json`. Other languages use the locale code as the filename. Keep IDs, part lists, assembly order and cable identifiers intact. [The builder](guide_i18n.py) reads the localized part catalogues and packages the [camera templates](../site/camera/) with the original verified geometry and engine. It updates the deployed checksums and leaves the archived camera project intact. The resulting `f50i/F50_B201_3D.html` also runs offline.

[Leader · 21 steps](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=en#L/prep) · [Follower · 32 steps](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=en#F/prep) · [Camera cable](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=en#F/camroute)

The [lesson source](../site/assembly/) ships in all 11 website languages. Select an arm, choose a chapter from Steps and drag the timeline or play it in either direction. Use X-ray to see under a cover. Select a lead or part to frame it. The arrow keys change steps and the space bar controls playback. Marks are kept in browser storage on the current device. Disconnect USB and power before assembly or disassembly.

~~~sh
python -B tools/check_assembly.py
python -B tools/check_guide_languages.py
python -B tools/assembly_offline.py ../Unseen_Hand_Assembly.html
~~~

The final command builds a single HTML file for offline use in a modern WebGL 2 browser. Only external references need a connection. Serve the complete Pages output over HTTP for the online version. The site builder copies the checked model files and the existing MIT-licensed Three.js module and license from the engineering archive.

The [model exporter](assembly_models.py) combines the workshop meshes, corrected turrets, F50I, camera, hardware and T74/T82 gauges. To regenerate the two display meshes in a separate folder, install NumPy and `fast-simplification==0.2.0` and run `python -B tools/assembly_models.py ../models`. No mesh reduction library is required for the ordinary Pages build. For printing, use the published 3MF projects.

The [motion code](../site/assembly/motion.js) uses the engineering insertion groups, the local axes in the display posture, and the cover paths in reverse. For the gripper it uses the [assembly sequence](../engineering/02_mechanism/assembly_sequence.json) and the 18-tooth, 2.512 mm pitch relationship. The animation returns from the 82 mm alignment opening to a 40 mm display pose. It illustrates placement and screw order. It does not verify tool clearance, joint limits or physical fit. The [lead samples](../site/assembly/assets/cables.json) follow the [wiring exports](../engineering/04_cad/wiring/) with the [illustrative camera tail](../docs/f50i/source/motion.py) blended across the 0.2 mm frame offset at F52. These are static routing examples. Measure the actual slack, connector clearance and usable cable length.

## Regenerate the parts listings

Use Python 3.12 or later from the repository root. The catalogue tool has no external dependencies. It reads the four J project manifests, per-component installed masses, the STEP/STL files and the original images. The component names and interface text are in [i18n](i18n/). Array order is significant. Keep the type names in the same order as the [English dictionary](i18n/en.json).

~~~sh
python -B tools/catalogue.py
python -B tools/catalogue.py --check
python -B tools/check_publication.py
~~~

The first command rewrites each `PARTS.md` and the [standalone HTML](../print/v0.2.2/Checklist.html) from [the template](checklist.template.html). The checks make no changes. Do not hand-edit generated tables. The localized revision notices come from [f50i-update.json](i18n/f50i-update.json). The archive download links still refer to v0.2.0. Update the version, manifests and documentation links together for a new release.

The downloaded HTML runs offline. Select a language or append a locale such as `#zh-TW`, `#ja` or `#ar` to the local file URL. Links to GitHub need network access. The first box on a row tracks printing and cleanup. The second box on a cover tracks installation. Use the export button before closing. The JSON schema matches [the service viewer](../workshop/Service.html). Importing merges marked IDs and does not erase current marks. The PDF uses independent checkboxes.

## Workshop sources

[workshop/source](../workshop/source/) preserves the separate workshop supplement and test scripts. They expect the original export folder structure. Work in a scratch folder. Extract the frozen engineering ZIP as `output/SO101_PETG/runs/v02/`, copy the contents of `workshop/source/` into `output/SO101_PETG/J_card/` and create `output/pdf/`. Use the engineering environment in [these notes](../docs/ENGINEERING.md). Run from `runs/v02/`. The original publishing environment also uses pypdfium2 for review, Microsoft JhengHei and Consolas from the Windows installation for the field card, and an installed Chromium browser for testing.

~~~powershell
$env:UH_TEMP = Join-Path $env:LOCALAPPDATA 'SO103-field-test'
$env:UH_OVERLAY = 'H'
$env:UH_FLEX_REV = '2'
$env:UH_ACTIVE_STUDIO = 'canopy_studio'
& $python ../../J_card/card_shots.py
& $python ../../J_card/fieldcard.py
& $python ../../J_card/portable.py
& $python ../../J_card/test_portable.py
~~~

The resulting PDF is in `output/pdf/` and the standalone J viewer is in `output/SO101_PETG/`. The cable map is the second page preview. `workshop.py` in the supplement is the historical final packaging step for the original print-only archive and sidecar. It expects `UnseenHand_J_Print.zip` from `engineering/src/print_bundle.py`. It is different from the engineering form builder of the same name. The already assembled workshop ZIP is available on the [release page](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/tag/v0.2.0).
