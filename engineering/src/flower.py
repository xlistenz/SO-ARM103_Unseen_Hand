"""Local web design for the parallel-gripper frame, forks and stationary housing.
No material is added to the rack, gear, axle bearing and camera clearance volumes."""
from rootplate import save
from leaf import *
from grove import cc,brep,limitmesh
import sys,time,traceback
def frame(s,version):
 # At each side replace the pair of rectangular rails, after the bearing platform.
 # Retain the curved ends, which position the two round guide shafts.
 a=Arbor()
 for k,h in enumerate([-1,1]):
  n=str(k)
  def q(tag,x,y,r,z=-5.1):a.node(n+tag,(x,h*y,z),r)
  def e(u,v,t=None,mid=.5):a.edge(n+u,n+v,*([(mid,t)] if t else []))
  q('a',20.,20.02,3.56);q('b',30.25-1.*h,21.10,3.64)
  q('c',42.44-1.66*h,20.57,3.47);q('d',55.72,18.92,3.78)
  q('e',30.77+.15*h,9.1,2.62,-5.56)
  # Both transverse assembly keys pass through the frame from below.
  # x45..49.2, |y|6..11 at w=74. The inboard root must flow around this.
  xf,yf,yg,splay,way={
    'E':(38.7,10.5,15.3,1.1,14.5),'F':(38.3,11.6,15.8,.85,15.0),
    'G':(38.2,6.5,2.8,1.2,2.57),'H':(39.,6.45,2.93,.8,2.38),
    'L':(38.95,5.82,2.92,.75,2.21),'M':(39.05,5.8,2.92,.80,1.95),
    'N':(38.6,6.25,3.06,1.2,2.17),'O':(39.,5.48,2.95,.78,2.18),
    'P':(38.7,5.39,2.98,.86,2.04),'Q':(38.35,5.96,2.99,.71,2.11),
    'J':(38.9,8.75,15.,1.25,15.4),'K':(39.8,8.15,15.4,1.2,15.75)
  }.get(version,(41.83,6.91,13.84,1.7,None))
  q('f',xf+splay*h,yf,2.6,-5.01)
  q('g',54.1 if version in 'LMNOPQ' else 53.2,yg,2.65,-5.1)
  q('u',16.32,6.55,2.33,-5.29)
  e('a','b',2.96);e('b','c',2.91);e('c','d',2.85)
  e('b','e',1.81);e('c','f',1.95)
  e('u','e',2.12);e('e','f',1.91);e('f','g',2.13,(45.87 if version in 'LMNOPQ' else 46.48,way*h,-5.08) if way else .5)
 a.edge('0e','1f',((37.42 if not way else 35.05,1.53,-5.41),1.93))
 if version=='B':
  # A split rib following the shaft-retainer end.
  a.node('root',(53.71,-.22,-5.29),2.43)
  a.edge('0f','root',(.5,1.89));a.edge('1f','root',(.5,1.88))
 P,F=a.build(True)
 P+=.46*(cc(P,F)[0][:len(P)]-P)
 if version in ('C','D') or way:
  # Conform the network undersides to a common first layer. Keep
  # the outside chords deeper than the internal diagonals.
  w=np.clip((np.abs(P[:,1])-10.)/9.,0.,1.)
  w=w*w*(3-2*w)
  P[:,2]=-6.88+.96*w+(P[:,2]+5.19)*(1.06 if version!='D' else 1.20)
 if s is None:return [(a,P,F)]
 m=limitmesh(P,F,3);hits=colliding(m)
 if len(hits):
  print('overlap',len(hits),np.unique(np.round(m.triangles_center[hits[:,0]]),axis=0)[:14]);raise ValueError('self overlap')
 g=brep(P,F)
 g=solid(g.intersect(box(12,66,-23.96,23.96,-8.,-2.02)))
 print('core',g.Volume(),flush=True)
 cutters=[box(23.7,50.4,-32,32,-10.,-.9),box(-50.4,-23.7,-32,32,-10,-.9)]
 w=s.cut(*cutters)
 print('frame grips',len(w.Solids()),w.isValid())
 return solid(w.fuse(g,g.mirror('YZ')))
def build_graph(a,relax=.50):
 P,F=a.build(True);P+=relax*(cc(P,F)[0][:len(P)]-P)
 m=limitmesh(P,F,3);hits=colliding(m)
 if len(hits):
  print('overlap',len(hits),np.unique(np.round(m.triangles_center[hits[:,0]]),axis=0)[:14]);raise ValueError('self overlap')
 return solid(brep(P,F))
def shoulder(s,version):
 # Leave all material around horns, case seats, retaining screws and cable
 # exits. Replace the solid wedge by a truncated, two-layer bifurcated web.
 a=Arbor()
 def node(n,x,y,z,r):a.node(n,(-x,y,z),r)
 def e(u,v,r=None,m=.5):a.edge(u,v,*([(m,r)] if r else []))
 node('low',56.82,23.08,.28,3.15);node('upp',56.83,33.62,-.35,3.06)
 node('inn',40.48,28.12,.24,3.35)
 node('m',40.14,13.34,.3,3.61)
 node('n',40.25,43.64,-.3,3.65)
 for i,h in enumerate((-1.,1.)):
  k=str(i)
  node(k+'a',56.48,13.2,14.36*h,3.73);node(k+'b',56.71,28.46+1.15*h,15.06*h,3.32)
  node(k+'c',56.39,43.62,14.84*h,3.62)
  node(k+'d',48.46,13.62,8.72*h,3.25);node(k+'e',48.62,28.42-2.85*h,9.42*h,3.18)
  node(k+'f',48.46,43.44,8.86*h,3.27)
  node(k+'g',56.65,13.42,4.64*h,3.27);node(k+'i',56.55,43.48,4.25*h,3.26)
  for u,v,r in [('a','b',3.04),('b','c',3.1),('d','e',2.93),('e','f',2.95),('b','e',None)]:
   e(k+u,k+v,r)
  for u,v,r in [('b','low',2.48 if i==1 else None),('e','inn',2.44),('g','low',2.42),('i','upp',2.42)]:
   if u=='b' and i==0:v='upp';r=2.54
   e(k+u,v,r)
 e('m','inn',3.02);e('n','inn',3.03);e('low','upp',2.62)
 e('upp','inn',2.4,(-49.74,33.77,-1.83))
 if version in ('C','D') or way:
  # Every sector of the outside web that approached the build plate is
  # lowered gently. The two centre nodes now start in the first layer.
  P,F=a.build(True);P+=.51*(cc(P,F)[0][:len(P)]-P)
  w=np.clip((-P[:,0]-52.)/5.,0.,1.)
  P[:,0]-=w*w*(3-2*w)*(.66 if version=='C' else 1.18)
  if s is None:return [(a,P,F)]
  assert not len(colliding(limitmesh(P,F,3)))
  g=solid(brep(P,F))
 else:g=build_graph(a,.51)
 g=solid(g.intersect(box(-59.8,-22.,4.6,52.,-21.,21.)))
 tail=box(-61.4,-32.0,16.38,40.76,-22.,22.)
 w=s.cut(tail)
 assert len(w.Solids())==2
 w=solid(w.fuse(g))
 if version=='A':return w
 # Smooth through-window at the forward shoulder land. The rear yoke
 # continues to support the motor, and its seat is left flat.
 contour=[(-22.82,.0),(-24.7,-4.62),(-30.28,-6.67),(-37.6,-8.6),(-42.96,-8.81),(-44.49,-4.04),(-43.01,2.),(-44.03,6.88),(-40.39,9.31),(-33.64,7.3),(-27.66,5.51),(-24.14,3.58)]
 w=solid(w.cut(aperture(contour,1,-1.,16.5)))
 rim=[e for e in w.Edges() if e.IsClosed() and e.geomType()=='BSPLINE' and e.Center().y<1.0]
 if len(rim)==1:w=solid(w.fillet(.77,rim))
 b=Arbor()
 for k,x,y,z,r in [('a',21.36,5.35,.15,2.52),('j',32.2,6.63,-.48,2.58),('b',40.6,7.64,-11.,2.61),
  ('c',40.3,6.74,11.5,2.64),('d',45.6,7.8,1.35,2.6)]:
  b.node(k,(-x,y,z),r)
 for j in ['a','b','c','d']:b.edge(j,'j',(.5,1.92))
 return join(w,b)
def evaluate(k,s,version):
 table={'F60':frame,'L10':shoulder,'F10':shoulder}
 return table[k](s,version)
if __name__=='__main__':
 for key in sys.argv[1:]:
  try:
   k=key[:-1];s=stock(k)
   print(key,s.Volume(),flush=True)
   w=evaluate(k,s,key[-1])
   save(key,w)
  except Exception:traceback.print_exc()
