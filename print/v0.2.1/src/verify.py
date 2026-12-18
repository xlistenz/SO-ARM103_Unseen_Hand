"""Verify published files, the geometry witness, volume connectivity and print overrides."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
import json
import re
import xml.etree.ElementTree as ET

import numpy as np
import trimesh as tm
from project import CFG, MODEL, resolve, read_model, getmesh

PACK = Path(__file__).resolve().parents[1]
BASE = PACK.parents[1] / 'engineering'
CODES = ['L10', 'F10']
MATERIAL = 'Metadata/project_settings.config'


def sections(t):
    # Intersect the original cap's centre line with the triangle soup in print coordinates.
    x, z = -.28301352, 19.582
    w = t[(t[:, :, 0].min(1) <= x) & (t[:, :, 0].max(1) >= x) &
          (t[:, :, 2].min(1) <= z) & (t[:, :, 2].max(1) >= z)]
    a, b, c = w[:, 0], w[:, 1] - w[:, 0], w[:, 2] - w[:, 0]
    dx, dz = x - a[:, 0], z - a[:, 2]
    det = b[:, 0] * c[:, 2] - c[:, 0] * b[:, 2]
    with np.errstate(divide='ignore', invalid='ignore'):
        u = (c[:, 2] * dx - c[:, 0] * dz) / det
        v = (b[:, 0] * dz - b[:, 2] * dx) / det
        ok = (u >= -1e-7) & (v >= -1e-7) & (u + v <= 1.0000001)
    return np.unique(np.round(a[ok, 1] + u[ok]*b[ok, 1] + v[ok]*c[ok, 1], 4))


def obj_config(z, code):
    obj, = [o for o in ET.fromstring(z.read(CFG)).findall('object')
            if o.find('metadata').get('value') == code + ' - Turret']
    return {t.get('key'): t.get('value') for t in obj.findall('metadata') if t.get('key')}


def audit():
    assert __debug__
    for row in (PACK/'SHA256SUMS.txt').read_text('utf8').splitlines():
        expected, path = row.split('  ', 1)
        f = (PACK/path).resolve()
        assert f.is_relative_to(PACK)
        assert sha256(f.read_bytes()).hexdigest() == expected, path
    mesh = {}
    for code in CODES:
        old, = (BASE/'04_cad/STL').glob('*/'+code+' - Turret.stl')
        src = sections(getmesh(old))
        assert len(src) == 4 and abs(src[2]-src[1]-7.1786) < .001
        path = PACK/'cad'/(code+' - Turret.stl')
        obj = tm.load_mesh(str(path))
        assert obj.is_volume and obj.body_count == 1 and len(obj.faces) == 129958
        mesh[code] = getmesh(path)
        assert len(sections(mesh[code])) == 2
    projects = json.loads((PACK/'checks/projects.json').read_bytes())
    count = 0
    for key, report in projects.items():
        actual = PACK/report['file']
        assert sha256(actual.read_bytes()).hexdigest() == report['sha256']
        source = BASE/'05_bambu'
        if key == 'all':
            source = source / actual.name
        else:
            source, = (source/'colors').glob({'L10':'01','F10':'03'}.get(key,key)+'_*.3mf')
        with ZipFile(actual) as z, ZipFile(source) as old:
            assert z.testzip() is None and all(not k.endswith('.gcode') for k in z.namelist())
            assert z.read(MATERIAL) == old.read(MATERIAL)
            cfg = ET.fromstring(z.read(CFG))
            assert len(cfg.findall('plate')) == len(report['plates'])
            modified = set()
            for plate in report['plates']:
                assert not plate['warnings']
                for code in set(plate['codes']) & set(CODES):
                    _, k, i = resolve(z, code)
                    assert i == plate['plate'] and obj_config(z, code) == obj_config(old, code)
                    data = read_model(z.read(k))
                    assert np.max(np.abs(data - mesh[code])) < 1e-5
                    spans = sections(data)
                    assert len(spans) == 2 and spans[0] < -33.6 and spans[1] > -25
                    modified.add(k)
                    count += 1
            if key not in CODES:
                assert z.read(MODEL) == old.read(MODEL)
                assert set(z.namelist()) == set(old.namelist())
                assert z.read(CFG).replace(b'face_count="129958"', b'face_count="129848"') == old.read(CFG)
                assert all(z.read(k)==old.read(k) for k in z.namelist()
                           if k != CFG and k not in modified and not k.endswith('.png'))
        print(key, 'OK')
    assert count == 6 and len(projects) == 7
    print('Verified all seven projects and six instances of the corrected turrets.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Assertions must be enabled.')
    audit()
