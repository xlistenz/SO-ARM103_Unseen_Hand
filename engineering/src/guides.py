"""Short locking hoods at board exits, base, rotating shoulder, wrist and the F6 carrier.
An unobstructed slot 6.8 wide x 6.63 deep is reserved in every saddle, with open axial ends.
"""
from channel import *
from interfaces import board,handle,SHIFT_PLATE
from dataclasses import dataclass
@dataclass
class Saddle:
 id:str
 kind:str
 parent:str
 ref:np.ndarray
 embed:float
 short:bool
 segment:str
def pose(x,z,p):return rr(x,np.cross(z,x),z,p)
def seats(arm):
 s=[]
 def add(suffix,kind,parent,x,z,p,d,short,seg):
  s.append(Saddle(arm+suffix,kind,arm+parent,pose(x,z,p),d,short,seg))
 add('03','bus','02',(0,0,1),(0,-1,0),(0,-24.6,-1.6),5.35,True,'01')
 # One fixed saddle and a free service arc at J1. A second saddle near the
 # actuator consumed the slack of the reference 150 mm cable at positive yaw.
 n=A([.9916077090345772,0,.12928322158423103])
 x=R('y',-np.degrees(np.arcsin(n[2])))[:3,:3]@A([0.,np.cos(np.deg2rad(21.)),np.sin(np.deg2rad(21.))])
 add('04','bus','01',x,n,(20.59,46.70,33.80),3.24,True,'12')
 # Independent channels on the two wrist faces, just beyond M5's cable exits.
 add('42','bus','40',(0,0,1),(0,1,0),(16.0,17.58,-8.7),4.46,True,'45')
 add('43','bus','40',(0,0,-1),(0,-1,0),(16.0,-17.58,-8.7) if arm=='F' else (12.9,-17.58,-6.15),4.46,True,'56')
 if arm=='F':
  add('05','cam','01',(0,0,1),(-1,0,0),(-24.92,59.5,-2.8),4.50,False,'cam')
  add('13','cam','11',(-1,0,0),(0,0,1),(-37.8,-37.35,27.5),2.32,True,'cam')
  add('41','cam','40',(0,0,-1),(-1,0,0),(-28.5,0.,6.3),2.55,True,'cam')
  add('52','cam','50',(0,1,0),(-1,0,0),(-16.4,19.3,-38.30),2.68,False,'cam')
 return s
def land(spec):
 h=7.60 if spec.short else 16.52
 # Keep space at the foot of the snap so the flexible tip is free to rebound.
 ps=[(-5.18,-spec.embed),(5.18,-spec.embed),(4.91,-.22),(4.91,1.71),(4.47,2.15),(3.40,2.15),(3.40,.0),(-3.40,0.),(-3.40,2.15),(-4.47,2.15),(-4.91,1.71),(-4.91,-.22)]
 return prism(ps,'x',-h,h)
def seat_shape(s,spec):
 a=go(land(spec),spec.ref)
 t=s.fuse(a)
 t=t.cut(*[go(c,spec.ref) for c in sockets([0],spec.short)])
 return solid(t.clean())
DIGITS={
 'L':[(0,5),(0,0),(3,0)],'F':[(3,5),(0,5),(0,0),None,(0,2.5),(2.4,2.5)],
 'V':[(0,5),(1.6,0),(3.2,5)],'1':[(.45,4.1),(1.8,5),(1.8,0),None,(.45,0),(3,0)],
 '2':[(0,5),(3,5),(3,2.7),(0,2.7),(0,0),(3,0)],'5':[(3,5),(0,5),(0,2.5),(3,2.5),(3,0),(0,0)]}
def legends(s,arm):
 import shapely as shp
 digits='L5V' if arm=='L' else 'F12V'
 cuts=[]
 for i,ch in enumerate(digits):
  x0=1.5+2.55*(len(digits)-1-2*i)
  current=[]
  for pt in DIGITS[ch]+[None]:
   if pt is None:
    if current:
     path=shp.LineString(current).buffer(.46,quad_segs=4)
     cuts.append(prism(list(path.exterior.coords)[:-1],'z',-.5,.54))
    current=[]
   else:current.append((x0-pt[0],14.28+pt[1]))
 return solid(s.cut(*cuts))
@lru_cache(None)
def altered(arm,key):
 initial={'00':'base','01':'basecap','02':'board','11':'j2cap','40':'wrist','50':'roll'}
 if key=='00':
  # Rounded lead clearance in the upper face of the first foot rib.
  s=solid(stock('base').cut(cx(12.8,18.85,30.6,7.4,24.8)))
 elif key=='02':s=legends(board(),arm)
 elif key=='50' and arm=='F':s=carrier_plain()
 elif key=='40' and arm=='F':
  # At J5 = -138.2 or -36.2 degrees this window aligns with a rear M2 seat.
  # Use before attaching the wrist to J4, with the leads out of the way.
  s=solid(stock('wrist').copy().cut(cz(5.20,-np.hypot(10.25,8.30),0.,-4.,12.)))
 else:s=stock(initial[key])
 for spec in seats(arm):
  if spec.parent==arm+key:
   if spec.id.endswith('04'):
    # Clear both fingers of the legacy spring clip just behind its tangent plane.
    n=spec.ref[:3,2]
    old=pose((0,1,0),n,(19.06162782129215,48.02473850986664,32.22643553386293))
    s=solid(s.cut(go(box(-6.,7.,-22.,-4.,0.,7.),old)).clean())
   s=seat_shape(s,spec)
 return s
def apply_guides(o,arm):
 if arm=='L':o['L51']=o['L51'].withshape(handle())
 # Centre the stock M1 cap in its twin dovetails. The URDF has a 0.0994 mm lateral offset.
 o[arm+'01'].transform=o[arm+'01'].transform@T(.0994,0,0)
 o[arm+'02'].transform=o[arm+'02'].transform@T(.0994,0,0)@SHIFT_PLATE
 for k in sorted({u.parent for u in seats(arm)}|{arm+'00'}):
  o[k]=o[k].withshape(altered(arm,k[1:]))
 for sp in seats(arm):
  parent=o[sp.parent]
  lid=cover(mark=sp.kind,short=sp.short)
  o[sp.id]=Part(sp.id,sp.kind.upper()+('_S' if sp.short else ''),parent.node,parent.transform@sp.ref,lid)
if __name__=='__main__':
 for arm in sys.argv[1:] or ['F','L']:
  for k in sorted({u.parent for u in seats(arm)}):
   try:
    s=altered(arm,k[1:]);m=mesh(s)
    print(k,pp(s),m.is_volume,m.volume,flush=True)
    for sp in [q for q in seats(arm) if q.parent==k]:
     c=go(cover(mark=sp.kind,short=sp.short),sp.ref)
     test=go(box(-7.45 if sp.short else -16.48,7.45 if sp.short else 16.48,-3.35,3.35,.02,6.58),sp.ref)
     print(sp.id,round(s.distance(c),4),round(test.distance(s),4),round(test.distance(c),4),flush=True)
   except Exception as e:print('failed',k,e,flush=True)
