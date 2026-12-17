"""Fit all stock SO101 horn positions to the same M3x6 button head envelope used by RB9.
The unmodified data mixes nominal bores of 5.2, 5.4 and 6.0 mm. Through holes, tee roofs
and tool clearances are changed; the actuation axes and screw circle stay fixed.
"""
from rig import *
from math import sqrt
from functools import lru_cache
import time
DHEAD=6.20
DSHANK=3.32
# dimensions in the actual joint coordinate frame, powered face at z=0
# index, physical idler seat, counterbore seat (drive), (idler), rear access depth
SEATS={
 'shoulder':(1,36.40,3.5,3.5,10.),'upper':(2,36.40,3.5,3.5,13.50),'fore':(3,36.40,3.5,3.5,12.),
 'wrist':(4,36.40,3.0,3.36,9.),'roll':(5,None,3.0,None,9.),'trigger':(6,None,3.5,None,6.)}
def ctrs(p):
 angle=math.atan2(6.9195,1.0588) if p=='trigger' else math.pi/4
 return [7.*A([np.cos(t),np.sin(t)]) for t in angle+np.arange(4)*(math.pi/2)]
def run3(d,x,y,z,w,u=None):
 c=cz(d,x,y,z,w)
 if u is not None:
  # printable roof, rotated about Z to match the original. The tip is truncated
  # so there is no single-vertex, notch-like peak at the top of the keyhole.
  r=d/2.;s=math.sqrt(.5)*r;f=.142*r
  roof=prism([(-s,0),(s,0),(s,s),(f,2*s-f),(-f,2*s-f),(-s,s)],'z',z,w)
  c=c.fuse(go(roof,T(x,y,0)@R('z',u))).clean()
 return c
def drill(p,shape,head=DHEAD,barrel=DSHANK):
 j,end,b,d,dep=SEATS[p];mat=pinfo(p)[2]
 tool=[]
 u={'upper':180,'fore':0,'shoulder':0,'wrist':90}.get(p,None)
 if p=='wrist':
  # Restore material first. The 2.80 mm original idler seat allows an M3x6
  # tip to approach the 03a case to within 0.10 mm at some angles.
  plugs=[go(run3(6.43,x,y,end+2.65,end+d,90),inv(mat)) for x,y in ctrs(p)]
  shape=solid(shape.copy().fuse(*plugs))
 for x,y in ctrs(p):
  # Make the insertion channel throughout the outer boss. Stop before a remote wall.
  tool.append(run3(barrel,x,y,-b-.1,1.2,u));tool.append(run3(head,x,y,-dep-.70,-b,u))
  if end:
   tool.append(run3(barrel,x,y,end-1.2,end+d+.1,u))
   tool.append(run3(head,x,y,end+d,end+dep+1.,u))
 if end is not None:
  # screw and drive recess. Preserve the source's pre-assembly slide-in groove.
  tool.append(cz(6.60,0,0,-2.04,.45))
  tool.append(cz(3.82,0,0,-dep-1.,-.88))
  tool.append(cz(6.48,0,0,end-.48,end+.92))
  if p=='wrist':tool.append(cz(21.45,0,0,end-.45,end))
 else:
  tool.append(cz(6.32,0,0,-dep-1.,.5))
 # Keep input geometry independent of OCCT's optional seam unification.
 s=shape.copy().cut(*[go(c,inv(mat)) for c in tool])
 return solid(s.clean())
def entrance(p,s):
 """Remove only the arrival path. Horn datums stay at 0 and 36.40.
 At q=0 the upper approaches from +Z and fore and wrist from +X.
 The projecting axle and horn screw no longer need to spring the fork open.
 """
 assert p in ('upper','fore','wrist')
 u=inv(pinfo(p)[2])
 def channel(r,lo,hi):
  return (box(-r,r,-.2,18.,lo,hi) if p=='wrist' else box(-.2,18.,-r,r,lo,hi))
 cut=[channel(3.10,-2.04,.33),channel(3.18,36.0,37.32)]
 if p=='wrist':
  # Clear the edge of the 20 mm rear disk without shaving either bearing plane.
  cut.append(channel(10.52,35.75,36.40))
  # M5 slides along world -Y (J4 -z). Its rear dowels and shroud pass
  # through the end rebate before the PA2 screws can reach their seats.
  cut.append(box(-9.42,9.42,-26.80,-22.75,48.04,53.80))
 w=s.copy().cut(*[go(t,u) for t in cut])
 try:return solid(w.clean())
 except AssertionError:return solid(w)
@lru_cache(None)
def on_stock(p):
 return drill(p,stock(p))
def tools_fit(p,shape,barrel=3.,head=5.70,centre=5.70,clear=.08):
 j,z,b,d,dep=SEATS[p];mat=pinfo(p)[2]
 model=go(shape,mat)
 out=[]
 for side,h,b0,sign in [('drive',0.,b,-1.),('idler',z,d,1.)]:
  if h is None:continue
  def cut(dia,x,y,a,b):
   z1,z2=h+sign*a,h+sign*b
   return cz(dia,x,y,min(z1,z2),max(z1,z2))
  for x,y in ctrs(p):
   tools=[cut(head+2*clear,x,y,b0+.02,dep+.12),cut(barrel+2*clear,x,y,-.4,b0+.04)]
   out+=tools
  tools=[cut((centre if sign<0 else 5.7)+2*clear,0,0,-.2,1.83 if sign<0 else .82)]
  if sign<0:tools.append(cut(3.45,0,0,.10,dep+.2))
  out+=tools
 common=model.intersect(cq.Compound.makeCompound(out))
 return sum(g.Volume() for g in common.Solids())
if __name__=='__main__':
 for k in sys.argv[1:] or SEATS:
  t=time.time()
  try:
   s=on_stock(k);m=mesh(s)
   print(k,'vol_removed',round(stock(k).Volume()-s.Volume(),1),'valid',m.is_volume,'faces',len(m.faces),'test',tools_fit(k,s),'t',round(time.time()-t,1),flush=True)
  except Exception as e:
   import traceback;traceback.print_exc()
