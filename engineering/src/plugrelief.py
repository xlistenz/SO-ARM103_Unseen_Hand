"""Keep the two rear 5264 connectors clear of the idler fork through the working angles.
Two tangent ends outside the angular interval maintain a rounded load path into the neck.
Dimensions use the nominal 03a pin group; revise against measured protrusions.
"""
from rig import *
from packet import cachepath
def profiles(a,b,inner,outer,half):
 def p(x,y,t):return V(x*np.cos(t)-y*np.sin(t),x*np.sin(t)+y*np.cos(t),0)
 t0=np.deg2rad(a);t1=np.deg2rad(b)
 u=p(inner,0,t0);v=p(inner,0,t1)
 b0=p(inner,-half,t0);b1=p(inner,half,t1)
 e=p(outer,half,t1);f=p(outer,-half,t0)
 o=np.hypot(outer,half)
 edge=cq.Edge
 # The outside arc can be over 180 degrees; the through point is at the angle bisector.
 es=[edge.makeThreePointArc(u,p(inner,0,(t1+t0)*.5),v),edge.makeLine(v,b1),edge.makeLine(b1,e),
     edge.makeThreePointArc(e,p(o,0,(t1+t0)*.5),f),edge.makeLine(f,b0),edge.makeLine(b0,u)]
 return cq.Wire.assembleEdges(es)
@lru_cache(None)
def cutter(k,r=11.11):
 j,theta,lo,hi={'shoulder':(1,0,-70.,70.),'upper':(2,0,-82.,78.),'fore':(3,0,-77.,80.),'wrist':(4,90,-83.,84.)}[k]
 outer=18.4;half=10.87
 # abs x<=1.15 entering from x=-1.5 and |y|<9.8. Radial nominal relief is 0.24.
 a,b=theta-hi,theta-lo
 wire=profiles(a-1.20,b+1.40,r,outer,half)
 low=34.61;high=46.09
 cut=cq.Solid.extrudeLinear(wire,[],V(0,0,high-low)).translate((0,0,low))
 corners=[e for e in cut.Edges() if abs(e.Length()-(high-low))<.00001 and 14.0<np.hypot(e.Center().x,e.Center().y)<17.]
 assert len(corners)==2
 cut=cut.fillet(1.30,corners)
 top=[e for e in cut.Edges() if abs(e.Center().z-high)<1.e-5]
 if top and k in ['upper','wrist']:
  try:cut=cut.fillet(1.05,top)
  except Exception:cut=cut.fillet(.72,top)
 return solid(cut)
def apply_clearance(k,s,r=11.11):
 if k not in ('shoulder','upper','fore','wrist'):return s
 ref=solid(s.copy())
 for er in [0.,-.01,-.025,.015]:
  work=ref.cut(go(cutter(k,r+er),inv(pinfo(k)[2])))
  for val in [work.clean(),work]:
   try:out=solid(val)
   except AssertionError:continue
   if 45.<ref.Volume()-out.Volume()<650.:return out
 raise ValueError('Unstable plug clearance cut on '+k)
def trial(a,version='final'):
 changes={}
 for num,k in [('10','shoulder'),('20','upper'),('30','fore'),('40','wrist')]:
  code=a+num
  s=cq.Shape.importBrep(str(cachepath(a,version)/(code+'.brep')))
  ss=apply_clearance(k,s)
  m=mesh(ss)
  print(code,round(s.Volume()-ss.Volume(),2),round(100.*(1.-ss.Volume()/s.Volume()),4),'vol ok',m.is_volume,len(m.faces),flush=True)
  assert m.is_volume
  changes[code]=(ss,m)
 return changes
def test(a):
 from plugcheck import sweep_test,installed
 d=installed(a)
 for code,(s,m) in trial(a).items():
  d[code]['mesh']=m
  s.exportBrep(str(TMP/(code+'_trim.brep')))
 return sweep_test(a,1.,labels=('step','large','extra'),use=d)
if __name__=='__main__':
 for a in sys.argv[1]:test(a)
