"""Exact planar kinematic sampling for rack/pinion, mesh clash screening + OCCT confirmation."""
from gripper import *
import shapely as shp
from shapely.affinity import translate,rotate as spin
import itertools, csv,json
D2=Path('02_mechanism');D2.mkdir(exist_ok=True)
def section(s,height=1.2):
 m=mesh(s,.008,.065)
 cut=m.section(plane_normal=[0,0,1],plane_origin=[0,0,height])
 return max([shp.Polygon(x[:,:2]).buffer(0) for x in cut.discrete],key=lambda x:x.area)
def profile_test(gear=None):
 if gear is None:gear=pinion()
 poly=section(go(gear,T(0,0,HORN_FRONT)))
 rackPoly=section(go(rack(),seat(6)))
 for tag,r in [('right',rackPoly),('left',section(go(rack(),R('z',180)@seat(6))))]:
  print(tag,'rack',r.bounds,round(r.area,3))
 print('gear',poly.bounds,round(poly.area,3))
 results=[]
 for w in np.arange(0,84.001,.05):
  g=spin(poly,phase(w),origin=(0,0))
  r=translate(rackPoly,(w-84)/2)
  area=r.intersection(g).area
  results.append([round(w,3),round(phase(w)-phase(0),5),r.distance(g),area])
 with (D2/'gear_sweep.csv').open('w',newline='') as f:
  out=csv.writer(f);out.writerow(['opening_mm','relative_rotation_deg','no_load_gap_mm','cross_area_mm2']);out.writerows(results)
 print('mesh gap min max, intersect area max',np.min(results,axis=0),np.max(results,axis=0),flush=True)
 return np.asarray(results)
def common(a,b):
 val=a.intersect(b);return float(sum(t.Volume() for t in val.Solids()))
def covers(a,b):
 return (np.minimum(a[1],b[1])>np.maximum(a[0],b[0])+1e-4).all()
def production_parts(w=40.,carrier=None,rb9=False):
 from finish import ready
 o=gparts(w,carrier=carrier,rb9=rb9)
 for k in ('F50','F60','F62L','F62R'):
  if k=='F50' and carrier is not None:continue
  o[k]=(ready(k),o[k][1])
 return o
def check(w,groups='all',carrier=None,rb9=False):
 from guides import altered,cover,seats
 parts={k:go(s,m) for k,(s,m) in production_parts(w,carrier=carrier,rb9=rb9).items()}
 parts['F52']=go(cover(mark='cam'),T(0,0,0. if rb9 else F6_ADJUST)@next(u for u in seats("F") if u.id=="F52").ref)
 hw=hardware(w,rb9);allp={**parts,**hw}
 bb={k:bounds(s) for k,s in allp.items()}
 pick=lambda k:k[:3] in ['F61','F62','F63','F64'] or k in ['F6horn']
 out=[]
 for k,l in itertools.combinations(allp,2):
  if k in hw or not covers(bb[k],bb[l]):continue
  if groups=='moving' and not (pick(k) or pick(l)):continue
  if groups=='fixed' and (pick(k) or pick(l)):continue
  p=common(allp[k],allp[l]);out.append((w,k,l,p))
  if abs(p)>.0001:print('COMMON',w,k,l,round(p,5),flush=True)
 return out
if __name__=='__main__':
 print(tooldims(),flush=True)
 profile_test()
 for k,(s,m) in production_parts().items():
  ms=mesh(s);print(k,ms.is_volume,ms.volume,flush=True)
 for label,legacy in [('',False),('_RB9',True)]:
  out=check(42,'fixed',rb9=legacy)
  for w in [0,4,42,80,84]:out+=check(w,'moving',rb9=legacy)
  with (D2/('tool_pair_checks'+label+'.csv')).open('w',newline='') as f:
   w=csv.writer(f);w.writerow(['opening_mm','first','second','intersect_mm3']);w.writerows(out)
  assert all(p<.0001 or (k=='F60' and l.startswith('bearing_bolt')) for x,k,l,p in out)
