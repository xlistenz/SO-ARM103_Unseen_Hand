"""Verify STEP solidity, STL volume and orientation versus every object actually saved in Studio.
--make creates additional neutral option models in the same CAD reference frames as the originals.
"""
import json,sys,zipfile,gc
from pathlib import Path
import numpy as np
import trimesh as tm
from scipy.spatial import cKDTree
from inspect_studio import basic,mesh_from,digest,text_json,save_json
from geom import cq
P=Path('05_bambu');C=Path('04_cad')
def make():
 from variants import tests
 d=C/'STEP_options';d.mkdir(exist_ok=True,parents=True)
 for label,items in tests():
  for key,s,*_ in items:
   assert s.isValid() and len(s.Solids())==1
   s.exportStep(str(d/(key+'.step')))
  print(label,flush=True)
def align(mesh):
 mesh.apply_translation(-np.r_[mesh.bounds.mean(0)[:2],mesh.bounds[0,2]])
 return mesh
def distance(a,b):
 return max(float(np.max(cKDTree(m).query(s)[0])) for m,s in [(a,b),(b,a)])
def inspect():
 main={v['id']:v for v in text_json(C/'validation_parts.json')}
 rows=[]
 for base,folder in [('',''),('options','STL_options'),('tools','assembly_tools'),('blocks','blocks'),('bench','bench'),('lids','STL_lids')]:
  from edition import current
  p=P/base;f=current(p);hash0=digest(f)
  with zipfile.ZipFile(f) as z:
   _,bed,files,_=basic(z)
   for key,fn in files.items():
    code=key.split(' - ')[0]
    model=align(mesh_from(z,fn).apply_transform(bed[key]))
    if not base:
     entry=main[code]
     cad=Path(entry['step']);st=Path(entry['stl'])
     assert entry['STEP_valid'] and entry['STEP_solids']==1
     vol=entry['STEP_volume_mm3']
     assert entry['stl_self_hits']==0
    else:
     name=key if base in ('options','lids') else code
     cad=C/('STEP_'+base if base in ('options','lids') else folder)/(name+'.step')
     st=C/folder/(name+'.stl')
     s=cq.importers.importStep(str(cad)).val()
     assert len(s.Solids())==1 and s.isValid(),key
     vol=s.Volume()
    stl=tm.load_mesh(str(st))
    assert stl.is_volume and stl.body_count==1,key
    z0=stl.bounds[0,2];assert abs(z0)<.0001,(key,z0)
    if base:
     from intersect3 import colliding
     assert not len(colliding(stl)),key
     if abs(vol/stl.volume-1.)>.0015:
      from metrology import integrate
      vol=integrate(s)[0]
    test=align(stl.copy())
    dev=distance(model.vertices,test.vertices)
    dc=distance(model.triangles_center,test.triangles_center)
    dv=abs(model.volume/test.volume-1.);dneutral=abs(vol/test.volume-1.)
    rec=dict(part=key,code=code,project=base or 'main',project_sha256=hash0,file=fn,step=cad.as_posix(),step_sha256=digest(cad),stl=st.as_posix(),stl_sha256=digest(st),
         stl_solids=1,step_solids=1,stl_faces=len(test.faces),studio_faces=len(model.faces),base_mm=float(z0),bidir_nearest_vertices_mm=dev,
         bidir_nearest_centroids_mm=dc,stl_studio_relative_volume_error=dv,step_stl_relative_volume_error=dneutral)
    print(key,dev,dc,dv,dneutral,flush=True)
    rows.append(rec);gc.collect()
 assert len(rows)==143 and len(set(q['code'] for q in rows))==143
 stats={k:max(q[k] for q in rows) for k in ('bidir_nearest_vertices_mm','bidir_nearest_centroids_mm','stl_studio_relative_volume_error','step_stl_relative_volume_error')}
 print('maxima',stats,flush=True)
 assert stats['bidir_nearest_vertices_mm']<.001 and stats['bidir_nearest_centroids_mm']<.001
 assert stats['stl_studio_relative_volume_error']<.0001 and stats['step_stl_relative_volume_error']<.005
 save_json(C/'production_parts.json',dict(objects=143,method='Apply actual saved object and build transforms. Remove translation only by centering bounds on XY and placing minimum Z at zero. Compare both nearest vertices and face centroids bidirectionally. Use STEP readback from validation_parts for main and read every auxiliary STEP independently. All meshes closed positive single bodies.',maximum=stats,items=rows))
if __name__=='__main__':
 if '--make' in sys.argv:make()
 inspect()
