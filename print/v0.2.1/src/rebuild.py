"""Rebuild the shared L10/F10 solid and the Bambu seed projects in a new directory."""
from pathlib import Path
import sys
import json
import shutil
import numpy as np
import trimesh as tm
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from turret import bridge, rib
from project import patch, reprint

PACK = Path(__file__).resolve().parents[1]
BASE = PACK.parents[1] / 'engineering'
sys.path.insert(0, str(BASE / 'src'))
from geom import mesh, read, bounds
from intersect3 import colliding


def volume(shape):
    props = GProp_GProps()
    BRepGProp.VolumePropertiesGK_s(shape.wrapped, props, 1e-6, True, True, False, False)
    return props.Mass()


def main(out):
    out.mkdir(exist_ok=False, parents=True)
    records = json.loads((BASE / '04_cad/validation_parts.json').read_bytes())
    a, b = (next(r for r in records if r['id'] == tag) for tag in ('L10', 'F10'))
    assert a['design_to_stl'] == b['design_to_stl']
    assert (BASE / a['stl']).read_bytes() == (BASE / b['stl']).read_bytes()
    original = read(BASE / a['step'])
    mesh(rib(), .012, .1).export(out / 'rib.ply')
    repaired = bridge(original)
    assert np.allclose(bounds(repaired), bounds(original), atol=.001)
    delta = volume(repaired) - volume(original)
    assert abs(delta - 215.5124) < .02, delta
    step = out / 'L10 - Turret.step'
    repaired.exportStep(str(step), write_pcurves=True, precision_mode=1)
    reread = read(step)
    assert reread.isValid() and len(reread.Solids()) == 1
    assert abs(volume(reread)/volume(repaired) - 1) < 1e-5
    stl = step.with_suffix('.stl')
    product = mesh(reread, .028, .15)
    product.apply_transform(np.array(a['design_to_stl']))
    product.export(stl)
    obj = tm.load_mesh(str(stl))
    assert obj.is_volume and obj.body_count == 1 and not len(colliding(obj))
    assert abs(obj.volume/volume(reread) - 1) < .002
    for f in [stl, step]:
        shutil.copyfile(f, out / f.name.replace('L10', 'F10'))
    projects = BASE / '05_bambu'
    for key, code in [('01', 'L10'), ('03', 'F10')]:
        source, = (projects / 'colors').glob(key + '_*.3mf')
        dest = out / ('seed_' + key + '.3mf')
        patch(source, dest, [code], BASE, out)
        reprint(dest, out / ('seed_' + code + '.3mf'), code)
    combined, = projects.glob('*.3mf')
    patch(combined, out / 'seed_combined.3mf', ['L10', 'F10'], BASE, out)
    print('Rebuilt both turrets and five 3MF seeds. Refresh thumbnails and slice in Bambu Studio.')


if __name__ == '__main__':
    if len(sys.argv) != 2 or not __debug__:
        raise SystemExit('Use python -B rebuild.py NEW_DIRECTORY with assertions enabled.')
    main(Path(sys.argv[1]).resolve())
