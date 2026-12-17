"""Parametric keep-out fixtures for a tabletop screening scenario; never purchased hardware.
Nominal reference at x=-65 mm, top z=0. Two clamps *per base*. Placement depends on measurements.
"""
from sweeps import *
from stiffness import text_json
from trimesh import creation
TABLE_EDGE=-65.
TABLE_T=24.
SEPARATION=500.
CLAMP_X=-40.
CLAMP_Y=32.75
def slab(x,y,z,X,Y,Z):
 return creation.box([X-x,Y-y,Z-z],T((x+X)/2,(y+Y)/2,(z+Z)/2))
def clamps(y=CLAMP_Y,x=CLAMP_X,edge=TABLE_EDGE,t=TABLE_T):
 obs={}
 for i,c in enumerate([y,-y]):
  data=[slab(x-9,c-7.5,17.50,x+9,c+7.5,20.5),slab(edge-18,c-5.,20.5,x+5.,c+5.,31.5),
        slab(edge-18,c-5.,-t-24.,edge-5.,c+5.,22.),slab(edge-14,c-5.,-t-24.,x+7.,c+5.,-t-13.),
        creation.cylinder(radius=4,height=50,sections=32,transform=T(x,c,-t-25.)),
        creation.cylinder(radius=8,height=3,sections=32,transform=T(x,c,-t-1.5))]
  obs['C'+str(i+1)]=compound(data)
 return obs
def keepout():
 # nominal envelope of a straight USB-C cable, terminal service and two insulated wires.
 # A removable tool never participates in kinematic collision tests.
 u=slab(-80.95,-42.5,43.6,-73.65,-18.05,55.85)
 b=creation.cylinder(radius=2.2,height=45,transform=T(-77.30,-65.,49.725)@R('x',90))
 c=slab(-83.7,12.2,4.0,-79.0,19.8,39.64)
 tool=compound(creation.cylinder(radius=2.35,height=70,sections=36,transform=T(-119.4,y,43.7)@R('y',90)) for y in [13.91,17.41])
 return {'USB':compound([u,b]),'power':c,'driver':tool}
def mclear(a,b,skip=(),cap=2000.):
 best=cap;pair=None
 for i,m in a.items():
  if i in skip:continue
  for j,n in b.items():
   if j in skip:continue
   if m.lower(n)>best:continue
   d=0. if m.contact(n) else m.distance(n)
   if d<best:best=d;pair=(i,j)
 return best,pair
def fixtures(arm,base=None):
 return {k:Item(v) for k,v in {**clamps(),**{i:p for i,p in keepout().items() if i!='driver'}}.items()}
def testbase(a):
 d=installed(a);p=linkmeshes({k:t for k,t in d.items() if t['node']==0})
 ground={k:Item(v.apply_transform(J[0])) for k,v in p.items()}
 c={k:Item(o) for k,o in clamps().items()};b={k:Item(o) for k,o in keepout().items()}
 v={}
 for k in [*b,*c]:
  if k in c:
   v[k]=mclear({k:c[k]},ground,skip=(a+'00',))
  else:
   v[k]=mclear({k:b[k]},ground)
 for j in b:v[j+'|clamp']=mclear({j:b[j]},c)
 v['power|USB']=mclear({'power':b['power']},{'USB':b['USB']})
 f=ground[a+'00'].m
 for i,k in enumerate(c):
  p=c[k].m.split(only_watertight=False)[0]
  # Foot height disambiguation: use identical sampling lattice on both sides.
  x,y=np.mgrid[CLAMP_X-8.75:CLAMP_X+9:.5,CLAMP_Y-7.25:CLAMP_Y+7.5:.5]
  rays=np.c_[x.ravel(),y.ravel()*(1 if i==0 else -1),np.full(x.size,100.)]
  t,j,_=f.ray.intersects_location(rays,np.tile([0.,0.,-1.],(x.size,1)),multiple_hits=False)
  ok=abs(t[:,2]-17.5)<.02
  v[k+'_foot']=dict(sampled=x.size,cells=int(ok.sum()),fraction=ok.sum()/x.size,covered_mm2=ok.sum()*.25,zmax=t[:,2].max())
  v[k+'_base_distance_mm']=c[k].distance(ground[a+'00'])
 v['cable_origin']=cables(a,[0,0,0,0,2.789,40.],read_bank(a,'d5'))['01'][0]
 return v
if __name__=='__main__':
 out={}
 for a in 'FL':
  v=testbase(a);print(a,v,flush=True);out[a]=v
 save_json(D2/'desk.json',dict(clamps_per_base=2,edge_x=TABLE_EDGE,thickness=TABLE_T,center_spacing=SEPARATION,clamp_contact=[CLAMP_X,CLAMP_Y,17.5],model=out))
