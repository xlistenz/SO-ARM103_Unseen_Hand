# Publication tools

> **[Print revision v0.2.1](../print/v0.2.1/README.md)** includes the repaired L10 and F10 centre ribs. Use the current 01 and 03 projects or the two individual reprints. The engineering tree, v0.2.0 downloads, assembly views and their checksums preserve the original geometry. The generator reads the revision reports and writes the current catalogues and checklist alongside the frozen v0.2.0 checklist. The current download page and proof files are in the print directory.

The documentation is organized by locale in [docs](../docs/). Each locale has an overview, a build and acceptance guide and a generated parts catalogue. The [root overview](../README.md) follows the English page with relative links adapted for the repository root.

## Regenerate the parts listings

Use Python 3.12 or later from the repository root. The catalogue tool has no external dependencies. It reads the four J project manifests, per-component installed masses, the STEP/STL files and the original images. The component names and interface text are in [i18n](i18n/). Array order is significant. Keep the type names in the same order as the [English dictionary](i18n/en.json).

~~~sh
python -B tools/catalogue.py
python -B tools/catalogue.py --check
python -B tools/check_publication.py
~~~

The first command rewrites each `PARTS.md` and the [standalone HTML](../workshop/UnseenHand_J_Checklist.html) from [the template](checklist.template.html). The checks make no changes. Do not hand-edit generated tables. The release URL in these tools refers to v0.2.0. Update the version, manifests and documentation links together for a new release.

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
