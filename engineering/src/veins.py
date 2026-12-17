"""Branching ventilation panels. Preserve four corner columns and the motor planes.
Only apply to the indicated (x,y or z) flange, using a different rib layout at each width."""
from leaf import *
import itertools
def closed(points):
 from scipy.ndimage import map_coordinates
 a=A(points,dtype=float)
 v=(np.roll(a,-1,axis=0)+4*a+np.roll(a,1,axis=0))/6.
 w=(np.roll(a,1,axis=0)+23.*a+23.*np.roll(a,-1,axis=0)+np.roll(a,-2,axis=0))/48.
 return np.stack([v,w],axis=1).reshape(-1,2)
def patterns(big=False,flip=False):
 # Narrow central spine with alternate openings which widen towards the
 # supporting bosses. The seed polygons are curved before making the ports.
 from shapely import Polygon
 if not big:
  sketch=[
   [(-8.9,-13.66),(-3.15,-14.64),(-.54,-10.71),(-.28,-7.41),(-2.54,-5.13),(-6.15,-6.85),(-8.7,-9.36)],
   [(.45,-14.28),(8.6,-14.28),(8.55,-9.13),(5.38,-5.03),(1.85,-5.57),(2.67,-8.41)],
   [(-8.56,-6.82),(-6.02,-4.23),(-2.94,-3.42),(-1.68,-.95),(-5.44,3.26),(-8.87,6.55)],
   [(-8.77,8.17),(-5.67,6.78),(-1.51,2.21),(1.48,1.88),(1.36,7.13),(-.98,10.54),(-5.91,14.68),(-8.84,14.1)],
   [(.08,14.4),(2.86,10.64),(3.16,5.38),(6.61,5.03),(8.81,9.52),(8.65,14.41)],
   [(-.16,-2.19),(3.38,-3.51),(5.65,-2.72),(8.94,-6.53),(8.75,3.44),(5.88,3.05),(3.78,.36),(.17,.49)]
  ]
 else:
  sketch=[
   [(-14.7,-14.3),(-9.6,-14.34),(-5.5,-10.18),(-6.54,-5.57),(-11.86,-7.4),(-14.31,-10.4)],
   [(-6.62,-14.13),(.34,-14.45),(4.16,-13.1),(3.82,-9.79),(-.73,-5.39),(-4.72,-5.14),(-2.71,-9.1)],
   [(6.85,-14.82),(14.33,-14.21),(14.57,-8.11),(9.76,-5.09),(4.82,-5.88),(6.71,-9.5)],
   [(-14.24,-6.97),(-10.53,-5.41),(-6.8,-3.32),(-7.,1.64),(-10.96,2.85),(-14.2,8.6)],
   [(-5.53,-.3),(-1.44,-4.0),(2.88,-3.52),(4.86,1.27),(-.55,4.23),(-4.49,3.22)],
   [(5.13,-3.82),(10.54,-3.21),(14.27,-5.88),(14.2,6.15),(11.55,5.26),(5.86,2.41)],
   [(-14.37,14.3),(-11.2,6.9),(-6.83,3.42),(-4.52,6.85),(-6.36,11.1),(-7.54,14.42)],
   [(-4.65,14.63),(-2.09,10.14),(-2.58,5.61),(2.01,5.58),(4.8,8.12),(4.25,13.84)],
   [(6.12,14.4),(7.55,10.15),(3.26,5.17),(6.6,3.77),(11.03,7.23),(14.5,8.47),(14.38,14.55)]
  ]
 v=[closed(p)*[(-1 if flip else 1),1] for p in sketch]
 for iteration in range(100):
  cells=[Polygon(r) for r in v]
  adjust=set()
  for i,j in itertools.combinations(range(len(v)),2):
   if cells[i].distance(cells[j])<2.65:adjust.add(i);adjust.add(j)
  if not adjust:break
  for i in adjust:v[i]=.973*v[i]+.027*np.mean(v[i],axis=0)
 print('ports',len(v),round(sum(o.area for o in cells),2),'min',min(x.distance(y) for x,y in itertools.combinations(cells,2)),flush=True)
 assert all(o.is_valid for o in cells)
 return v
def swap(s,ax,edges,centre,big=False,flip=False):
 a,b=edges
 assert b>a
 p=patterns(big,flip)
 half=14.48 if big else 7.68
 # Fill all square vent cut-outs flush with the two exact seating planes.
 x,y=centre
 mask=prism([(x-half,y-14.99),(x+half,y-14.99),(x+half,y+14.99),(x-half,y+14.99)],'xyz'[ax],a,b)
 s=solid(s.fuse(mask).clean())
 shapes=[r+A(centre) for r in p]
 s=solid(s.cut(*[aperture(r,ax,a-.048,b+.048) for r in shapes]))
 # Select just the new port rims. Never reach into the motor or into a screw seat.
 seeds=A([v[0] for v in shapes])
 ed=[]
 for e in s.Edges():
  if not e.IsClosed() or e.geomType()!='BSPLINE':continue
  q=A(e.startPoint().toTuple())
  if min(abs(q[ax]-a),abs(q[ax]-b))<.0001 and np.linalg.norm(np.delete(q,ax)-seeds,axis=1).min()<.0001:ed.append(e)
 print('rims',len(ed),'of',2*len(p))
 if ed:s=solid(s.fillet(.41,ed))
 return s
def replace_ports(k,s):
 if k[1:] in ('11','31'):
  s=swap(s,1,(-52.6,-49.6),(-39.8499,-.5),flip=True)
  return swap(s,1,(-20.,-17.),(-39.8499,-.5))
 if k[1:]=='20':return swap(s,1,(0.,4.8),(-46.585,-.5),big=True)
 if k[1:]=='30':return swap(s,1,(-24.8,-20.),(-39.8499,-.5))
 if k[1:]=='10':return swap(s,0,(-59.8,-55.),(70.4,.4))
 raise KeyError(k)
if __name__=='__main__':
 from rootplate import save
 import traceback
 for key in sys.argv[1:]:
  try:
   print(key)
   s=stock(key)
   u=replace_ports(key,s)
   print('change',u.Volume()-s.Volume())
   save(key+'P',u)
  except Exception:traceback.print_exc()
