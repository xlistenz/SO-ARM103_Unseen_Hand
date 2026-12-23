"""Check the original Chinese and English build sequence and model data shipped on Pages."""
from collections import Counter
import csv
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'site/assembly/assets'
MECH = ROOT / 'engineering/02_mechanism'


def read(name):
    return json.loads((DATA / (name + '.json')).read_bytes())


def insertion_tracks(arm):
    def code(k):
        if k.startswith(arm + 'plug'):
            return arm + '_J5_5264_ref_' + ('N' if '-' in k else 'P')
        return 'F50I' if k == 'F50' else k

    src = json.loads((MECH / f'insertion_{arm}.json').read_bytes())
    return [dict(id=s['stage'].split('/')[1], moving=list(map(code, s['insert'])),
                 screws=s['then_fasten'], axis=s['from_axis']) for s in src['steps']]


def main():
    if not __debug__:
        raise RuntimeError('Run without -O')
    data = read('models')
    zh, en = read('lessons'), read('en')
    cables, tracks = read('cables'), read('tracks')
    with (MECH / 'screws.csv').open(encoding='utf-8-sig') as f:
        screws = {r['id']: r['arm'] for r in csv.DictReader(f)}
    for a, count, printed, caps in [('L', 21, 20, 8), ('F', 32, 36, 16)]:
        assert len(zh[a]) == len(en[a]) == len(set(s['id'] for s in zh[a])) == count
        for l, r in zip(zh[a], en[a]):
            assert all(l[key] == r[key] for key in ('id', 'add', 'focus', 'wires'))
            assert all(all(s[k] for k in ('parts', 'title', 'chapter', 'actions', 'check')) for s in (l, r))
        ids = [s['id'] for s in zh[a]]
        assert ids.index('plugs') < ids.index('join') < ids.index('basecaps')
        rows = {r['id']: r for r in data[a]}
        assert len(rows) == len(data[a])
        parts = {k for k, r in rows.items() if r['kind'] in ('print', 'cover')}
        covers = {k for k, r in rows.items() if r['kind'] == 'cover'}
        assert len(parts) == printed and len(covers) == caps and 'F50' not in parts
        assert Counter(k for s in zh[a] for k in s['add']) == Counter(parts)
        assert {k for s in zh[a] for k in s['focus']} <= parts
        assert Counter(k for r in cables[a] for k in r['covers']) == Counter(covers)
        assert [r['id'] for r in cables[a] if r['kind'] == 'bus'] == ['01','12','23','34','45','56']
        assert {r['id'] for r in cables[a]} == set(en['routes'][a])
        assert tracks[a] == insertion_tracks(a)
        assert all(set(s['moving'] + s['screws']) <= rows.keys() for s in tracks[a])
        assert {k for k in screws if screws[k] == a} == {
            k for k,r in rows.items() if r.get('type') in ('PA2', 'M3')}
        if a == 'F':
            assert ids.index('mesh') < ids.index('camera') < ids.index('camroute')
            assert {'F50I','T74','T82','rail1','rail2','bearing1','bearing2'} <= rows.keys()
            assert sum(r['kind']=='cameraPlug' for r in rows.values()) == 2
            routes = [r['points'] for r in cables[a] if r['kind']=='camera']
            assert all(np.allclose(l[-1], r[0], atol=.001) for l,r in zip(routes, routes[1:]))
        n = data['vertices'][a]
        blob = (DATA / (a + '.bin')).read_bytes()
        xyz = np.frombuffer(blob, '<f4', n*3).reshape(-1, 3)
        assert np.isfinite(xyz).all()
        off = 0
        for k, r in rows.items():
            assert r['offset'] == off and r['count'] % 3 == 0
            ix = np.frombuffer(blob, '<u4', r['count'], 12*n + off)
            assert ix.max() < n
            pts = xyz[ix.min():ix.max()+1]
            assert np.allclose(pts.min(0),r['min'],atol=.001), k
            assert np.allclose(pts.max(0),r['max'],atol=.001), k
            off += 4 * len(ix)
            if k in covers:
                assert r['guide'] in parts and len(r['knots']) == len(r['moves'])
                assert r['knots'][0] == 0 and r['knots'][-1] == 1 and not any(r['moves'][0])
        assert 12*n + off == len(blob)
        print(a, len(rows), 'meshes', count, 'steps', printed, 'printed parts', caps, 'covers')


if __name__ == '__main__':
    main()
