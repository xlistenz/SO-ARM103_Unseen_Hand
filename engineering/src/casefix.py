"""PA2 x 6 mounting screws follow the SO-101 servo mesh and case axes.
Keep individual ear heights. Print orientation is used to put a relieved roof
on the horizontal bores. The service volumes are checked in screw space.
"""
from horns import run3
from rig import *
from dataclasses import dataclass
# powered face, opposite case, Y signs in VM, printed +Z direction in VM
LAYOUT={
 'base':(18.10,17.90,[-1,1],'x'),
 'shoulder':(18.10,18.10,[-1],'y'),
 'j2cap':(18.20,18.00,[1],'x'),
 'upper':(18.10,18.10,[-1,1],'x'),
 'fore':(18.10,18.10,[-1],'y'),
 'j4cap':(18.30,17.90,[1],'x'),
 'wrist':(18.40,None,[-1,1],'x'),
 'roll':(18.10,18.30,[-1,1],'x')}
@dataclass
class Seat:
 name:str
 mat:np.ndarray   # local screw +Z outward, local Y up (from plate)
 length:float     # length through plastic up to start of pilot
def screw(origin,axis,up):
 return rr(np.cross(up,axis),up,axis,origin)
def offset(p):
 i,name,part=pinfo(p)
 if p=='basecap':part=part@T(.0994,0.,0.)
 return inv(part)@VM[i+1]
def slide():
 d=R('y',18.)[:3,0]
 return screw(A([9.1513,0.,28.1648])-38.2853*d,-d,[0.,-1.,0.])
def seats(p):
 out=[];m=offset(p)
 if p in LAYOUT:
  h,k,signs,up=LAYOUT[p]
  for sign in signs:
   for x,z,depth in [(-16.50,1,h),(-20.30,-1,k)]:
    if depth is None:continue
    b=screw((x,10.25*sign,z*depth),[0.,0.,z],[1.,0.,0.] if up=='x' else [0.,1.,0.])
    out.append(Seat(('A' if z==1 else 'B')+('1' if sign==1 else '2'),m@b,2.50 if p=='wrist' else 2.2))
 if p=='basecap':
  for sign in [-1,1]:
   out.append(Seat('C'+str(1 if sign==1 else 2),m@screw((-37.1978,20.35*sign,2.),[0.,sign,0.],[0.,0.,-1.]),3.00))
 if p=='handle':out.append(Seat('D1',slide(),1.25))
 return out
def apply(p,s,shank=2.34,head=4.36):
 cutters=[]
 for q in seats(p):
  cutters.append(go(run3(shank,0,0,-q.length-.5,.13,0.),q.mat))
  h={'handle':13.5,'basecap':3.5,'wrist':3.5,'base':10.}.get(p,9.55)
  cutters.append(go(run3(head,0,0,0.,h,0.),q.mat))
 if p in ('j2cap','j4cap'):
  # The shoulder-mounted screws pass through small extra apertures in the cap.
  for x,z in [(-16.5,1),(-20.3,-1)]:
   t=screw((x,-10.25,21.95*z),[0.,0.,z],[1.,0.,0.])
   cutters.append(go(run3(head,0,0,0.,6.,0.),offset(p)@t))
 if p=='base':
  for sign in [-1,1]:
   a=sorted([sign*12.35,sign*17.75])
   cutters.append(go(cy(1.68,-37.1978,2.,*a),offset(p)))
 if p=='roll':cutters.append(go(cz(1.68,0,0,-9.7,-1.5),slide()))
 if not cutters:return s
 out=s.copy().cut(*cutters)
 try:return solid(out.clean())
 except AssertionError:return solid(out)
def selftest(p,s):
 v=[]
 for q in seats(p):
  # d2.10 shank, d3.98 head shank and driver plus access. Position tolerance 0.05 radial.
  tools=[cz(2.10,0,0,-q.length-.36,-.05),cz(3.98,0,0,.045,30.)]
  v.extend(go(g,q.mat) for g in tools)
 overlap=0 if not v else sum(g.Volume() for g in s.intersect(cq.Compound.makeCompound(v)).Solids())
 m=mesh(s)
 return round(overlap,4),m.is_volume,len(m.faces)
if __name__=='__main__':
 from guides import altered,handle
 from horns import drill
 for p in sys.argv[1:] or [*LAYOUT,'basecap','handle']:
  try:
   if p in ('base','wrist','j2cap','basecap'):s=altered('F',PRINTED[p])
   elif p=='handle':s=handle()
   else:s=stock(p)
   if p in ('shoulder','wrist','roll','upper','fore'):s=drill(p,s)
   a=apply(p,s)
   print(p,round(s.Volume()-a.Volume(),2),selftest(p,a),flush=True)
  except Exception as e:
   import traceback;traceback.print_exc()
