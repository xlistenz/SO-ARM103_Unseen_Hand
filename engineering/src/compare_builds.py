"""Compare a full independent build against the current release, including actual 3MF geometry.
Run from v02 with python src/compare_builds.py ABSOLUTE_BUILD_DIR [--output PATH].
Calculates discrete surface distances, not a certified continuous Hausdorff bound.
"""
from pathlib import Path
from zipfile import ZipFile
import argparse,sys,json,xml.etree.ElementTree as ET
import numpy as np
import verify as v
from rebuild_compare import sample
from contextlib import contextmanager
@contextmanager
def root(q):
    origin=v.BASE
    def use(d):v.BASE=d;v.P=d/'05_bambu';v.C=d/'04_cad'
    try:
        use(q)
        yield
    finally:use(origin)
def inspect(a):
    with root(a):
        return v.neutral()
def mesh(blob):
    m=ET.fromstring(blob).find('.//{*}mesh')
    assert m is not None
    V=np.array([[p.attrib[t] for t in 'xyz'] for p in m.find('{*}vertices')],dtype=float)
    F=np.array([[p.attrib[t] for t in ('v1','v2','v3')] for p in m.find('{*}triangles')],dtype=np.int64)
    return V,F
def project(a,key,n,np0,no):
    with root(a):result=v.studio(v.P/key,n,np0,no)
    folder=a/'05_bambu'/key
    with ZipFile(folder/result['filename']) as z:
        doc=ET.fromstring(z.read('3D/3dmodel.model'))
        build=[p.attrib for p in doc.find('{*}build')]
        comps=[p.attrib for p in doc.findall('.//{*}component')]
        files=[next(v for k,v in d.items() if k.endswith('}path')).lstrip('/') for d in comps]
        assert len(set(files))==n
        files=list(dict.fromkeys(files))
        check=v.data(folder/'checked_project.json')['objects']
        process=v.data(folder/'saved_parameters.json')
        records=v.data(folder/'mass_time.json')['totals']
    return result,build,comps,files,check,process,records
def compare(a,b,key,n,np0,no):
    p0,p1=[q/'05_bambu'/key for q in (a,b)]
    before,after=[project(q,key,n,np0,no) for q in (a,b)]
    oa,build,comps,files,check,process,total=before
    ob,build2,comps2,files2,check2,process2,total2=after
    assert (files,build,comps)==(files2,build2,comps2)
    assert all(process[k]==process2[k] for k in ('project','per_object_overrides','material_slot','local_modifiers'))
    diffs={}
    with ZipFile(p0/oa['filename']) as z0,ZipFile(p1/ob['filename']) as z1:
        for item,r,s in zip(files,check,check2):
            assert all(r[k]==s[k] for k in ['part','plate','settings'])
            x,y=z0.read(item),z1.read(item)
            if x!=y:
                m0,m1=mesh(x),mesh(y)
                assert len(m0[1])==r['triangles'] and len(m1[1])==s['triangles']
                left=sample(m0,m1);right=sample(m1,m0)
                delta=s['volume_mm3']-r['volume_mm3']
                diffs[r['part']]=dict(item=item,before_triangles=r['triangles'],after_triangles=s['triangles'],
                    volume_delta_mm3=delta,forward=left,reverse=right)
                assert max(left['max_mm'],right['max_mm'])<.05 and abs(delta)<1.0,(item,diffs[r['part']])
    delta={g:{k:total2[g][k]-total[g][k] for k in ['net_g','plate_g','time_s']} for g in total}
    assert max(abs(d['plate_g']) for d in delta.values())<1 and max(abs(d['time_s']) for d in delta.values())<180
    return dict(release=oa,rebuild=ob,identical_build_and_component_transforms=True,identical_583_settings_and_per_part_options=True,
                identical_object_files=n-len(diffs),other_tessellations=diffs,rebuild_minus_release=delta)
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('build',type=Path)
    p.add_argument('--output',type=Path)
    args=p.parse_args()
    a,b=v.BASE,args.build.resolve()
    assert a!=b
    steps=v.data(b/'cache/reproduction.json')
    last={s['job']:s['exit'] for s in steps}
    assert len(last)==24 and not any(last.values()),last
    assemblies=inspect(a)
    assert assemblies==inspect(b)
    partsets=[{r['id']:r for r in v.data(q/'04_cad/validation_parts.json')} for q in (a,b)]
    assert set(partsets[0])==set(partsets[1])
    cadvol=max(abs(x['CAD_volume_mm3']-partsets[1][k]['CAD_volume_mm3']) for k,x in partsets[0].items())
    assert cadvol<1.
    for key in partsets[0]:
        np.testing.assert_allclose(*[pts[key]['design_to_stl'] for pts in partsets],atol=1e-6,rtol=1.e-9)
    for label in assemblies:
        sets=[v.data(q/'04_cad'/('UH02H_'+label+'_check.json'))['items'] for q in (a,b)]
        assert len(sets[0])==len(sets[1])==assemblies[label]
        assert {it['name']:it['solids'] for it in sets[0]}=={it['name']:it['solids'] for it in sets[1]}
    report=dict(scope='Rebuilt from pinned reference models, 16 topology fields, and 30 cable archives in a separate empty working directory. Re-sliced all six projects in Bambu Studio. Physical tolerances and prints not tested.',
       measurement='Same transform and plate checked for every part. For differing XML geometry inspect each vertex, centroid and edge midpoint to the opposite triangle surface, both directions. Discrete metric in mm. Slicing time and material estimates may vary with software scheduling.',
       tasks=steps,assembly_item_counts=assemblies,main_parts_with_same_orientations=len(partsets[0]),max_abs_CAD_volume_difference_mm3=cadvol,
       groups={})
    for key,n,np0,no in [('',84,11,1437),('tools',4,2,56),('options',24,12,448),('blocks',2,2,28),('bench',5,2,71),('lids',24,3,504)]:
        entry=compare(a,b,key,n,np0,no)
        report['groups'][key or 'main']=entry
        print(key or 'main',n,entry['identical_object_files'],entry['rebuild_minus_release'],flush=True)
    report['passed']=True
    where=args.output or (b/'cache/production_rebuild.json')
    where.write_text(json.dumps(report,indent=2),encoding='utf8')
if __name__=='__main__':
    if not __debug__:raise SystemExit('Disable Python optimization')
    main()
