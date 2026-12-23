"""Regenerate the assembly lesson assets. Display only, never use for fabrication.

    python -m pip install numpy fast-simplification==0.2.0
    python -B tools/assembly_models.py OUT

Tested with Python 3.12. Uses site_service.py for current turret and F50I
geometry. The standalone F50I viewer supplies the example board and hardware
in gripper coordinates. The service viewer supplies all other installed parts,
including the legacy fasteners, at the presentation pose (40 mm jaw opening).
Wiring is handled separately.

Each arm file starts with vertices[arm] XYZ triples in world millimetres
(little-endian float32), followed by triangle elements (little-endian uint32).
Per-object offsets are bytes from the start of the element array. The count
is the number of indices. Use face normals after decimation.

Moves are [dx, dy, dz, degrees] from seated to removed. For covers rotate
about the world axis through pivot before translating. See service_view.js.
Hardware slide distances are illustration offsets, not clearance checks.
The camera assembly path requires the posts and front screws to remain with
the board. Its example connector envelope and the rear screws are detached.
"""
from pathlib import Path
import argparse, base64, csv, gzip, json, re, sys, zlib
import numpy as np


def read_service(root):
    html = (root / 'workshop/Service.html').read_text('utf8')
    payload = re.search('<script id="binary"[^>]*>([^<]+)', html)[1]
    data = json.loads(zlib.decompress(base64.b64decode(payload)))
    book = json.loads(re.search('const book=(.*?),sheets=', html)[1])
    book['F50I'] = book.pop('F50')
    book['F50I'][2] = '腕部相機一體座'
    return data, book


def camera(root):
    html = (root / 'docs/f50i/F50_B201_3D.html').read_text('utf8')
    meta = json.loads(re.search('id="metadata">([^<]+)', html)[1])
    blob = gzip.decompress(base64.b64decode(re.search('id="mesh"[^>]*>([^<]+)', html)[1]))
    colors = dict(re.findall(r'(\w+):0x([a-f0-9]{6})', html.split('const C={')[1].split('}')[0]))
    for key, part in meta['parts'].items():
        if part['group'] not in ('posts','backs','tops','camera'):
            continue
        xyz = np.frombuffer(blob, '<i2', 3*part['count'], part['offset']).reshape(-1,3)
        indices = np.frombuffer(blob, '<u4', 3*part['tris'], part['ioff'])
        v = xyz * part['scale'] + part['center']
        color = '#' + colors[part['mat']]
        if key not in ('B201_chip','B201_graphite'):
            yield key, color, v, indices
            continue
        # scene.py pcbmock includes the example plug block and three strain
        # relief bands. Isolate the full block (including its back cap) in
        # camera coordinates. The carrier slide in service.py EXCLUDES it.
        cam = np.array(meta['camera'])
        uvn = (v-cam[:3,3])@cam[:3,:3]
        mask = ((uvn>[-2.91,-9.92,-3.64])&(uvn<[8.61,-1.50,9.75])).all(1)
        tri = indices.reshape(-1,3)
        is_plug = mask[tri].all(1)
        assert np.array_equal(is_plug,mask[tri].any(1))
        assert is_plug.sum()==(108 if key=='B201_chip' else 264)
        assert uvn[tri[~is_plug],2].min()>7
        for name, subset in [(key,~is_plug),('B201_plug_'+key[5:],is_plug)]:
            keep, mapping = np.unique(tri[subset],return_inverse=True)
            yield name, color, v[keep], mapping.ravel()


def unpack(mesh):
    n = mesh['N']
    blob = base64.b64decode(mesh['data'])
    xyz = np.frombuffer(blob, '<u2', 3*n).reshape(-1,3)
    indices = np.frombuffer(blob, '<u4' if n>65535 else '<u2', 3*mesh['F'], (9*n+3)//4*4)
    return xyz * mesh['step'] + mesh['a'], indices


def objects(data, arm, root):
    parts = data['arms'][arm]['parts']
    for key, part in parts.items():
        if part['wire']:
            continue
        matrix = np.array(part['m']).reshape(4,4)
        yield key, part['c'], matrix, *unpack(data['meshes'][part['mesh']])
    if arm == 'F':
        # carrier.py translates the donor by +0.20 mm to reach gripper G.
        # The board viewer already expresses its parts in G, not F50 STEP.
        matrix = np.array(parts['rail1']['m']).reshape(4,4)
        local = np.array(parts['F50I']['m']).reshape(4,4)
        assert np.allclose(local[:3,:3],matrix[:3,:3])
        assert np.allclose(local[:3,3]-matrix[:3,3],.2*matrix[:3,2],atol=1e-6)
        for key, color, xyz, indices in camera(root):
            yield key, color, matrix, xyz, indices


        from site_service import triangles
        for key in ['T74', 'T82']:
            v = triangles(root / f'engineering/04_cad/assembly_tools/{key}.stl').reshape(-1,3)
            # Undo print placement in engineering/src/jig.py, then stages.py gaugepart.
            if key == 'T74':
                v = v * [1,-1,-1] + [0,0,12]
            else:
                v += [0,0,57]
            yield key, '#E4B34B', matrix, v, np.arange(len(v))


def vec(v):
    return np.round(v,7).tolist()


def slide(part, axis, distance):
    part.update(axis=vec(axis), moves=[[0,0,0,0], [*vec(axis*distance),0]])


def describe(k, color, matrix, xyz, book, covers, bolts, camera_axis):
    p = dict(id=k, color=color)
    orient = matrix[:3,:3]
    if k in book:
        p.update(kind='print', color=book[k][0], name=book[k][2])
        if k in covers:
            lift = covers[k]
            steps = lift['steps']
            knots = {2:[0,1],5:[0,.19,.54,.8,1],8:[0,.2,.32,.45,.61,.73,.87,1]}
            p.update(kind='cover', guide=lift['guide'], knots=knots[len(steps)],
                     pivot=vec(matrix[:3,3]), axis=vec(orient[:,1]),
                     moves=[[*vec(orient@[-x,0,z]),-angle] for x,z,angle in steps])
    elif k in bolts:
        spec = bolts[k]
        through = spec['through']
        p.update(kind='screw', type=spec['type'], application=spec['application'],
                 through='F50I' if through=='F50' else through, name=spec['type']+' × 6 mm')
        # New bolts are positioned in their own +Z withdrawal frame. Legacy
        # RB9 parts instead have the gripper orientation, possibly reversed.
        z = xyz[:,2]
        assert abs(np.ptp(z) - float(spec['head_h_mm']) - 6) < .015, k
        ends = [np.ptp(xyz[abs(z-h)<2.1,:2],axis=0).mean() for h in (z.min(),z.max())]
        assert abs(max(ends)-float(spec['head_d_mm'])) < .015 and max(ends)>min(ends)+.5, k
        slide(p, orient[:,2] * (1 if ends[1]>ends[0] else -1), 15)
    elif k.startswith('B201_plug_'):
        p.update(kind='cameraPlug',name='B201 USB')
        slide(p,-camera_axis,18)
    elif k.startswith('B201_'):
        p.update(kind='camera',name='B201 '+k[5:])
        p.update(axis=vec(camera_axis))
    elif k.startswith(('top','back')):
        back = k.startswith('back')
        p.update(kind='screw',type='M2.5',application='back' if back else 'top',
                 through='F50I' if back else 'B201_pcb', name='M2.5 × 5 mm')
        slide(p,-camera_axis if back else camera_axis,15)
    elif k.startswith('post'):
        p.update(kind='post',name='M2.5 × 9 mm')
        slide(p,camera_axis,15)
    elif k.startswith('rail'):
        p.update(kind='rail',name='Ø6 × 125 mm')
        slide(p,orient[:,0],128)
    elif k.startswith('bearing'):
        p.update(kind='bearing',name='MF106')
        slide(p,orient[:,2],11)
    elif k.startswith('T'):
        p.update(kind='jig',name='74 mm rack spacer' if k=='T74' else '82 mm gauge')
        slide(p,orient[:,2],81 if k=='T74' else 25)
    elif 'PCB_' in k:
        p.update(kind='pcb',name='XIAO '+k.split('_')[1])
    elif '_5264_' in k:
        p.update(kind='plug',name=k[2:4]+' 5264 '+k[-1])
    elif k in ('F6servo13','F6servo18','F6horn') or re.fullmatch('[LF]M[1-6][HI]?',k):
        kind = 'drive' if k.endswith(('H','horn')) else 'idler' if k.endswith('I') else 'motor'
        p.update(kind=kind,name='J'+('6' if k.startswith('F6') else k[2])+' '+kind)
    else:
        raise ValueError(k)
    return p


def simplify(xyz, indices, kind):
    import fast_simplification
    # Weld the viewer's split crease normals before quadric edge collapse.
    xyz, index = np.unique(xyz.view('V24').ravel(),return_inverse=True)
    xyz = xyz.view('<f8').reshape(-1,3)
    f = index.ravel()[indices].reshape(-1,3).astype(np.int32)
    ratio = dict(print=.17,cover=.36, motor=.26,screw=.16,camera=.50).get(kind,.4)
    count = max(440 if kind=='screw' else 1300,int(len(f)*ratio))
    if count < len(f):
        xyz, f = fast_simplification.simplify(xyz, f, target_count=count, agg=4)
    return xyz, f.ravel()


def build(root, out):
    sys.path.insert(0,str(root / 'tools'))
    from site_service import update_geometry
    data, book = read_service(root)
    update_geometry(data)
    with (root/'engineering/02_mechanism/screws.csv').open(encoding='utf-8-sig') as f:
        bolts = {r['id']:r for r in csv.DictReader(f)}
    manifest = dict(vertices={},pose=data['pose'])
    out.mkdir(parents=True,exist_ok=True)
    # docs/f50i/source/service.py. Disconnect cable, remove back screws, then
    # move the assembled board, top screws and posts together along +N and +V.
    g = np.array(data['arms']['F']['parts']['rail1']['m']).reshape(4,4)
    theta = np.deg2rad(37)
    normal = g[:3,:3] @ [0,-np.sin(theta),np.cos(theta)]
    up = g[:3,:3] @ [0,np.cos(theta),np.sin(theta)]
    manifest['cameraMoves'] = [[0,0,0,0],[*vec(2*normal),0],[*vec(2*normal+55*up),0]]
    for arm in 'LF':
        points, faces = bytearray(), bytearray()
        covers = data['arms'][arm]['moves']
        manifest[arm] = []
        for key, color, matrix, xyz, indices in objects(data,arm,root):
            p = describe(key,color,matrix,xyz,book,covers,bolts,normal)
            if p['kind']=='camera':
                p['moves'] = manifest['cameraMoves']
            vertices, f = simplify(np.ascontiguousarray(xyz,'<f8'),indices,p['kind'])
            v = (vertices@matrix[:3,:3].T + matrix[:3,3]).astype('<f4')
            assert np.isfinite(v).all() and f.min()>=0 and f.max()<len(v), key
            p.update(min=v.min(0).astype(float).round(5).tolist(),max=v.max(0).astype(float).round(5).tolist(),
                     offset=len(faces),count=len(f))
            faces.extend((f+len(points)//12).astype('<u4').tobytes())
            points.extend(v.tobytes())
            manifest[arm].append(p)
        manifest['vertices'][arm] = len(points)//12
        print(arm,len(manifest[arm]),len(faces)//12,'triangles',len(points)+len(faces),'bytes',flush=True)
        (out/(arm+'.bin')).write_bytes(points+faces)
    installed = {p['id'] for arm in 'LF' for p in manifest[arm]}
    assert len(book)==56 and len(bolts)==150 and installed >= set(book) | set(bolts)
    assert len(installed) == sum(len(manifest[arm]) for arm in 'LF')
    (out/'models.json').write_text(json.dumps(manifest,ensure_ascii=False,separators=(',',':')),encoding='utf8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path)
    parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    build(args.root.resolve(),args.out)
