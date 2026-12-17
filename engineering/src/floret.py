"""Small shaped apertures in the wrist and the passive surfaces of the end mounts.
Preserve cable exits, the central snap lock, fasteners, pedestal collars & horn lands.
Coordinates are local to the part, mm.  Negative space only."""
from veins import *
from rootplate import save
import sys,traceback
def pierce(s,profiles,axis,a,b,rad=.45):
 from shapely import Polygon
 P=[closed(p) for p in profiles]
 if len(P)>1:
  for _ in range(100):
   ns=set();gap=1.e6
   for i,j in itertools.combinations(range(len(P)),2):
    d=Polygon(P[i]).distance(Polygon(P[j]))
    gap=min(gap,d)
    if d<2.87:ns.update([i,j])
   if not ns:break
   for i in ns:
    P[i]=.975*P[i]+.025*np.mean(P[i],axis=0)
  print('min throat',gap,'edge after round',gap-2*rad,flush=True)
  assert gap>2.39
 s=solid(s.cut(*[aperture(p,axis,a,b) for p in P]))
 # An opening shall pass through the entire wall thickness. No blind channels.
 seeds=A([p[0] for p in P])
 rims=[]
 for e in s.Edges():
  if e.geomType()!='BSPLINE' or not e.IsClosed():continue
  q=A(e.startPoint().toTuple())
  if np.linalg.norm(seeds-np.delete(q,axis),axis=1).min()<.0001:
   assert min(abs(q[axis]-a),abs(q[axis]-b))>.00001
   rims.append(e)
 print(len(rims),'full rings of',2*len(P),flush=True)
 if rims and rad:s=solid(s.fillet(rad,rims))
 return s
def hand(s,v):
 # Three unequal arches to either side of the grip base. The narrow side
 # has two openings to preserve material around the elevated rear bolt.
 s=pierce(s,[
  [(-4.85,12.62),(-1.37,11.17),(6.24,11.11),(11.,11.56),(9.68,14.73),(6.12,16.58),(1.29,15.13),(-3.83,15.74)],
  [(-8.77,18.08),(-5.,17.01),(1.88,18.21),(.74,21.2),(-3.15,24.29),(-6.74,27.86),(-8.49,25.65)],
  [(-4.33,29.1),(-.34,24.06),(3.75,18.58),(7.32,18.76),(5.99,22.81),(.9,30.86),(-4.6,32.5)]
 ],1,-27.,-12.65,.4)
 return pierce(s,[
  [(-7.06,12.22),(-2.89,11.79),(1.66,11.85),(-.34,15.68),(-4.47,20.13),(-7.48,19.56)],
  [(-8.89,22.33),(-5.13,22.21),(-1.7,19.64),(-3.22,25.43),(-6.91,31.38),(-8.06,29.68)]
 ],1,15.6,32.,.43)
def wrist(s,v):
 # The follower retains a solid web all the way behind F41. A hole at
 # the leader location would interrupt the saddle and its snap return.
 if v!='F':s=pierce(s,[
   [(-8.69,6.41),(-5.12,6.53),(.27,9.1),(-.08,12.53),(-4.23,16.42),(-8.15,16.4)],
   [(1.37,4.63),(7.52,5.06),(8.96,8.18),(8.38,16.04),(4.03,16.33),(3.77,11.43)]
 ],0,-32.,-15.1,.48)
 if v=='A':return s
 return pierce(s,[[(-8.59,8.17),(-5.17,8.52),(4.24,8.73),(4.57,12.02),(-1.34,16.37),(-6.98,17.2),(-8.85,14.69)]],0,15.,36.,.45)
def lid(s,v):
 # Only on the stationary narrow top bar. Snap legs never receive cuts.
 return pierce(s,[
   [(-10.25,41.5),(-3.32,41.49),(.52,43.83),(-2.22,47.33),(-10.75,50.92)],
   [(-10.49,54.25),(-5.28,51.31),(-.93,48.98),(3.85,51.89),(7.53,55.63),(-6.58,56.28)],
   [(3.4,41.55),(10.19,41.46),(11.18,51.88),(7.04,51.54),(2.56,48.02)]
 ],2,53.1,63.,.46)
def plaque(s,v):
 # The two small screw-post patterns occupy the right hand side.  Do not
 # cut into their contact faces or the square dovetail at the centre.
 return pierce(s,[
  [(-22.77,15.4),(-22.69,.29),(-18.62,4.57),(-13.15,5.81),(-12.87,10.35),(-18.81,16.89)],
  [(-15.97,18.25),(-14.13,13.01),(-12.02,11.22),(-10.25,12.5),(-10.42,17.95)],
  [(-21.87,-7.47),(-16.9,-5.73),(-11.16,-9.51),(-10.29,-2.25),(-12.09,3.51),(-18.95,1.99)],
  [(-22.06,-17.29),(-15.13,-18.),(-11.84,-14.51),(-16.19,-9.84),(-22.62,-9.1)],
  [(-11.94,-17.95),(-4.05,-17.87),(.65,-14.47),(.17,-10.92),(-5.96,-11.05)]
 ],2,-.2,4.2,.57)
def carrier(s):
 # A vented Y in the existing one-millimetre secondary membrane. Leave the
 # two 3 mm longitudinal mounting rails, connector and camera saddle intact.
 return pierce(s,[
  [(-8.69,19.46),(-3.97,19.4),(.13,23.12),(-4.16,26.76),(-8.56,28.91)],
  [(3.01,19.41),(8.32,19.47),(8.57,28.96),(3.4,26.17),(1.18,24.03)],
  [(-5.28,29.33),(-.21,25.06),(5.06,29.32),(.44,29.79)]
 ],2,-43.,-40.42,.18)
func={'01':lid,'02':plaque,'40':wrist,'50':hand}
def small(k,s,v):
 if k=='F50':return carrier(s)
 return func[k[1:]](s,'F' if k=='F40' else v)
if __name__=='__main__':
 for key in sys.argv[1:]:
  try:
   k=key[:-1];s=stock(k);print('initial',key,s.Volume(),flush=True)
   out=small(k,s,key[-1]);save(key,out)
  except Exception:traceback.print_exc()
