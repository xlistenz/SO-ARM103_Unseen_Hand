"""Clearance from the added material during positive-Z approach at T82.
The original independent wrist, drive and sliding module must be built first.
"""
from hardware import *
from shapely.geometry import MultiPoint
def evaluate():
 gear=bodies(82)
 mast=casing()['added']
 row=j(P/'02_mechanism/assembly_sequence.json')['09_drive']
 start=A(row['translation_from'])
 assert np.allclose(start,[0.,0.,16.])
 slide={k:gear[k]for k in ('F60','metal','F65L','F65R','F62L','F62R','F63L','F63R','F64L','F64R','screw')}
 # 'screw' includes additional stationary original fasteners. Sweeping this superset
 # is conservative. 'metal' covers both original 125 mm rails and the two bearings.
 slide['T82']=tri(C/'assembly_tools/T82.stl').apply_translation([0.,0.,57.])
 print(slide['T82'].bounds,flush=True)
 out={'new_geometry':'F50I extension only, before adding camera, its spacers, screws and cable. G, mm. Check original 82 mm symmetric opening. Convex hull in YZ of each installed mesh swept by +16 mm Z, including the T82 gauge. A superset of original screws is conservatively swept with the front module. Positive distances certify separation only for the listed rigid motion relative to the extension. Existing gear engagement, existing screw fits, harness, gripper-to-stock and hands excluded.','motion_from_G':start,'opening_mm':82.,'by_group':{}}
 def hull(mesh):return MultiPoint(mesh.vertices[:,1:]).convex_hull
 a=hull(mast)
 for key,m in slide.items():
  h=hull(m);b=np.asarray(h.exterior.coords)
  sweep=MultiPoint(np.vstack([b,b+start[1:]])).convex_hull
  distance=a.distance(sweep)
  out['by_group'][key]=dict(YZ_separation_lower_mm=float(distance),swept_YZ_box=sweep.bounds)
  print(key,round(distance,4),sweep.bounds,flush=True)
 assert all(e['YZ_separation_lower_mm']>0 for e in out['by_group'].values())
 out['minimum_mm']=min(v['YZ_separation_lower_mm']for v in out['by_group'].values())
 save(TMP/'drive82.json',out)
if __name__=='__main__':evaluate()
