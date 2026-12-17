"""Physical service envelopes: removing each hood outwards, side-loading a wire,
and using a straight projected plug extraction channel at the drive outlets.
Reference plug blocks are deliberately replaceable dimensions, not kit measurements.
"""
from trace3d import *
from tones import *
from cable import get_tip
from harness import ZERO
from packet import change_width,GR0
from itertools import product
from scipy.spatial import ConvexHull
LABELS={'BUS','BUS_S','CAM','CAM_S'}
def parents(arm,k):
 key=k[1:]
 return arm+{'03':'02','04':'01','05':'01','13':'11','41':'40','42':'40','43':'40','52':'50'}.get(key,key[0]+'0')
def clearance(unit,others,exclude,limit):
 gap=limit;at='--'
 for k,v in others.items():
  if k in exclude:continue
  if v.lower(unit)>=gap:continue
  d=0. if v.contact(unit) else unit.distance(v)
  if d<gap:gap=d;at=k
  if not gap:break
 return gap,at
def exit_caps(arm,d,w,obstacles):
 res={}
 for k,p in d.items():
  if p['label'] not in LABELS:continue
  r=2. if p['label'].startswith('CAM') else 1.6
  parent=parents(arm,k)
  # Take the rigid cap straight off once both rows of flexible hooks have disengaged.
  z=Item(p['mesh'])
  runs=[]
  for h in np.arange(0.,18.01,.5):
   delta=T(-max(0,h-3.),0,min(h,3.)) if k[1:]=='03' else T(0,0,h)
   z.update(w[k]@delta)
   val,j=clearance(z,obstacles,{k,parent} if h<=2.25 else {k},6.)
   below=pts(z.tr,z.m.vertices)[:,2].min()
   if below<val:j='table';val=below
   runs.append((val,j,h))
  stop=[v for v in runs if v[0]<.0005]
  # Test the side lay-in over the complete covered run using circular section plus clearance.
  half=(7.35 if p['label'].endswith('_S') else 16.27)-.50
  probe=Item(slab(-half,-r,3.315-r,half,r,3.315+9.+r))
  probe.update(w[k])
  wire,obs=clearance(probe,obstacles,{k},4.)
  tags=[j for g,j,h in runs if g<.001]
  res[k]=dict(parent=parent,path='3 mm normal then 15 mm towards rear' if k[1:]=='03' else '18 mm normal',hood_min=min(runs),first_hit_mm=stop[0][2] if stop else None,layin_min=wire,layin_obstacle=obs,
      obstacles=sorted(set(tags)),exit_direction=w[k][:3,2],saddle_centre=pts(w[k],[0.,0.,3.315]))
 return res
def outlet_block(i,arm,sg,ns,travel,gauge):
 # Across the cord width, across its thickness, protrusion beyond molded face.
 w,t,dep=gauge
 if arm=='F' and i==6:
  B=slab(4.95-w/2,14.-t/2,-42.3-dep-travel,4.95+w/2,14.+t/2,-42.31)
  return B.apply_transform(ns[5]@GR0)
 B=slab(-1.50-t*.5,sg*4.95-w*.5,-16.4-dep-travel,-1.50+t*.5,sg*4.95+w*.5,-16.41)
 return B.apply_transform(ns[i-1]@VM[i])
def exits(a,d,q,obs,gauge):
 ns=fk(q)
 results={}
 for i in range(1,7):
  for s in [-1,1] if i<6 else ([1] if a=='F' else [-1]):
   ignore={a+'M'+str(i),'F6servo13' if i==6 else '','F6servo18' if i==6 else ''}
   test=[]
   for r in (0.,3.,6.,9.,12.):
    block=Item(outlet_block(i,a,s,ns,r,gauge))
    gap,j=clearance(block,obs,ignore,10.)
    test.append([r,gap,j])
   results['J%d%s'%(i,'+' if s==1 else '-')]=test
 return results
def probe(a,q=None):
 d=installed(a);outs={}
 q=SHOW if q is None else q
 w=topose(d,q)
 objs={k:Item(t['mesh']) for k,t in d.items()}
 for k,t in objs.items():t.update(w[k])
 objs.update(fixtures(a))
 hood=exit_caps(a,d,w,objs)
 for k,g in hood.items():
  if g['first_hit_mm'] is not None or g['layin_min']<.12:print(k,'hood',g['hood_min'],g['first_hit_mm'],'line',g['layin_min'],g['layin_obstacle'],flush=True)
 inout={}
 for gauge in [(7.8,3.6,5.70),(8.80,4.2,5.70)]:
  test=exits(a,d,q,objs,gauge)
  inout[str(gauge)]=test
  print(a,'plug',gauge,[(k,'first',next((t[0],t[2]) for t in v if t[1]<.001)) for k,v in test.items() if any(t[1]<.001 for t in v)],flush=True)
 save_json(D2/('service_'+a+'.json'),dict(pose=q,hood=hood,plug=inout))
if __name__=='__main__':
 for arm in 'FL':probe(arm)
