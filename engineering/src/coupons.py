"""Fit plate. No purchased gauges or extra jointly installed components are assumed.
Cuts at the ends of coupons are deliberately square and visible. Units mm.
"""
from guides import *
from horns import run3
from printaxis import DIRS
from studio import save_json
from packet import cachepath,read
@lru_cache(None)
def double(d):
 # Project both internal guide wires directly from the selected .025 part. Match its
 # 16 mm length and pitch. The two pads and the interconnecting web print flat.
 s=jaw(d)
 ring=cq.Face.makeFromWires(cq.Wire.makePolygon([V(x,y,.0) for x,y in [(-22.,-6.5),(22.,-6.5),(22.,6.5),(-22.,6.5)]],close=True))
 w=[u for f in s.intersect(ring).Faces() for u in f.innerWires() if bounds(u)[1,0]-bounds(u)[0,0]>9.]
 assert len(w)==2
 core=box(-15.9,15.9,-3.2,3.2,-6.,10.)
 for x in [-16.,16.]:
  core=core.fuse(cz(13.8,x,0,-6.,10.))
 core=solid(core.clean())
 ed=[e for e in core.Edges() if abs(e.Length()-16)<.001 and abs(e.Center().x)<14]
 if ed:core=core.fillet(1.4,ed)
 holes=[cq.Solid.extrudeLinear(u,[],V(0,0,16.4)).translate((0,0,-6.2)) for u in w]
 core=core.cut(*holes)
 # One through four striations identify 6.0, 6.1, 6.2, 6.3. On the non-bed side.
 count=int(round((d-6.0)*10))+1
 for x in np.linspace(-1.,1.,count)*1.49*(count-1):
  core=core.cut(box(x-.53,x+.53,-1.96,1.96,-6.6,-5.15))
 return solid(core)
@lru_cache(None)
def rail_end():
 return solid(frame().intersect(box(54.,64.3,-25.,25.,-8.3,16.2)))
@lru_cache(None)
def gear_seat():
 return solid(frame().intersect(box(-18.95,18.95,-25.,36.,-8.3,16.2)))
@lru_cache(None)
def short_rack():
 s=go(rack(),translate_jaw(42.)@seat(6))
 return solid(s.intersect(box(-14.5,14.5,-20.,-2.,-4.,4.)))
def bar():
 # Support the printed sample on a real flat web, just as on F20.
 s=strip(33.05,0).fuse(box(-16.525,16.525,-10.08,10.08,-11.90,-7.36))
 s=s.cut(*sockets([0]))
 return solid(s)
def screw_test():
 # Bed at z=0. Rows include threaded pilots and a power-horn button-head trial.
 slab=box(-24.,24.,-18.,18.,0.,7.2)
 slab=slab.fillet(2.35,[e for e in slab.Edges() if abs(e.Length()-7.2)<.01])
 for i,x in enumerate([-15.,0.,15.]):
  spigot=[5.70,5.80,5.90][i]
  thread=[2.54,2.66,2.78][i]
  # upper pedestal and lead-in identical to F60 (datum -0.5 raised to 7.2)
  slab=slab.fuse(cz(spigot,x,9,7.,9.24))
  slab=slab.cut(cz(thread,x,9,-.2,9.45)).cut(cone(thread,thread+.42,x,9,8.92,9.24))
  slab=slab.cut(cz([1.56,1.68,1.80][i],x,-.3,1.68,7.4))
  slab=slab.cut(cone([1.56,1.68,1.80][i],[1.95,2.07,2.19][i],x,-.3,6.89,7.20))
  slab=slab.cut(cz([3.20,3.32,3.45][i],x,-9.6,-.1,7.5))
  slab=slab.cut(cz([6.,6.2,6.4][i],x,-9.6,3.5,8.0))
  for j in range(i+1):
   slab=slab.cut(box(x+2*j-i-.46,x+2*j-i+.46,13.85,16.35,6.4,7.8))
 slab=slab.cut(box(-24.5,-20.6,14.6,19.,-.5,8.))
 return solid(slab)
def gauge():
 # Outside arcs for bend checking. Upper edge = R15, lower edge = R7.
 # A 4.00 hole and two straight-sided notches (3.2 and 4.0) aid identification.
 s=cz(30.,0,0,0,3.).fuse(cz(14,24.,0,0,3.),box(9,24,-7,7,0,3))
 s=s.cut(box(17.4,20.6,-7.4,-.5,-.2,3.2)).cut(box(14.,18.,.6,7.4,-.2,3.2))
 s=s.cut(cz(20.,0,0,-.5,3.5),cz(4.,24.3,0.,-.2,3.2))
 return solid(s.clean())
def pin_trial():
 # Four positive drive keys with the exact pitch circle and orientation. A first fit
 # on the actual horn is required before tightening any fastener.
 return pinion(2.25)
def index_card():
 # Use the same height, external walls and orientation as the real parts.
 # 'bearing' 0.16, 'drive' 0.12, 'load' 0.20, 'cover' 0.16.
 for k,d in enumerate([6.0,6.1,6.2,6.3]):
  yield 'Q0'+str(k+1),'D%.1f'%d,double(d),DIRS['-z'],'bearing',False
 yield 'Q05','RAIL',rail_end(),DIRS['z'],'bearing',False
 yield 'Q06','SEATS',gear_seat(),DIRS['z'],'bearing',True
 yield 'Q07','PILOTS',screw_test(),DIRS['z'],'bearing',False
 yield 'Q08','DRIVER',pin_trial(),DIRS['-z'],'drive',False
 for i in ['A','B']:
  yield 'Q09'+i,'RACK',short_rack(),DIRS['z'],'drive',False
  yield 'Q10'+i,'WASHER',washer(),DIRS['z'],'drive',False
  yield 'Q11'+i,'NAIL',src('100'),DIRS['x'],'drive',False
 yield 'Q12','LAND',bar(),DIRS['y'],'load',True
 yield 'Q13','HOOK',cover(mark='bus'),DIRS['-z'],'cover',False
 yield 'Q14','BEND',gauge(),DIRS['z'],'cover',False
 yield 'Q15','TONGUE',solid(jaw().intersect(box(-1.95,23.2,-12.75,8.45,-6.2,10.2))),DIRS['-z'],'bearing',True
 yield 'Q16','KEY',solid(rack().intersect(box(-2.1,2.7,-4.1,9.1,-16.,.1))),DIRS['x'],'drive',False
 import ytest
 yield from ytest.group()
def packet():
 folder=cachepath('Q','final');folder.mkdir(exist_ok=True)
 summary={}
 for k,label,s,u,pr,sup in index_card():
  from intersect3 import colliding
  m=mesh(s)
  if len(colliding(m)):
   for tol,ang in [(.016,.12),(.010,.105),(.008,.085),(.003,.07)]:
    m=mesh(s,tol,ang)
    if m.is_volume and not len(colliding(m)):break
   assert not len(colliding(m)),k
  o=m.copy().apply_transform(u)
  print(k,label,pp(s),'volume',round(m.volume,2),'ok',m.is_volume,'size',o.extents.round(1),flush=True)
  assert m.is_volume and s.isValid()
  np.savez(folder/(k+'.npz'),V=m.vertices,F=m.faces)
  s.exportBrep(str(folder/(k+'.brep')))
  summary[k]=dict(group="test",label=label,orientation=u,mode=pr,enable=sup,tr=np.eye(4),node=0,box=m.bounds,volume=m.volume,triangles=len(m.faces))
 save_json(folder/'manifest.json',summary)
if __name__=='__main__':packet()
