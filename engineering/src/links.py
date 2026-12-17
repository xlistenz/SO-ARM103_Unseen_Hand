"""Reconstruct print-through SIMP regions as smoothed windows. All through openings
run in the build direction. Hole boundaries are interpolated as periodic B-splines.
The centres, horn supports and motor mounts are preserved from SO-101 STEP.
"""
from channel import *
import shapely as sh
from shapely import affinity
from skimage.measure import find_contours
from scipy.ndimage import gaussian_filter,gaussian_filter1d
from shapely.geometry import Polygon
from scipy.interpolate import CubicSpline
from simp import FOLDER
def norm(p):return np.eye(4) if p=='upper' else T(0,-20,0)@R('x',180)
X0=-25.5;X1=49.8
def polys(region):
 if isinstance(region,Polygon):return [region] if not region.is_empty else []
 return [p for p in region.geoms if isinstance(p,Polygon) and not p.is_empty]
@lru_cache(None)
def section(p):
 s=go(trimmed(p),inv(norm(p)))
 face=cq.Face.makeFromWires(cq.Wire.makePolygon([V(x,12,z) for x,z in [(X0,-38),(X1,-38),(X1,38),(X0,38)]],close=True))
 t=s.intersect(face)
 assert len(t.Faces())==1
 w=t.Faces()[0].outerWire()
 pts=np.array([v.toTuple() for v in w.sample(1300)[0]])[:,::2]
 return w,Polygon(pts)
def windows(p,arm,key,minwall=2.9,r=1.62,limit=.49,restrict=None):
 data=np.load(FOLDER/(arm+'_'+p+'_'+key+'.npz'))
 x,z=data['xedge'],data['zedge']
 dx=x[1]-x[0];dz=z[1]-z[0]
 f=data['rho'].copy();f[~data['mask']]=1.
 c=find_contours(np.pad(gaussian_filter(f,.42),1,constant_values=1.),limit)
 land=section(p)[1].buffer(-minwall)
 if restrict is not None:land=land.intersection(restrict)
 raw=sh.union_all([Polygon(t*A([dx,dz])+[x[0]-.5*dx,z[0]-.5*dz]).buffer(0) for t in c])
 # local manufacturing constraints. Eliminate narrow openings and limit unsupported islands
 void=raw.intersection(land)
 void=void.buffer(minwall*.51).buffer(-minwall*.51).intersection(land).buffer(-r).buffer(r)
 keep=[Polygon(t.exterior) for t in polys(void) if t.area>=20.]
 if any(a.distance(b)<minwall for i,a in enumerate(keep) for b in keep[:i]):
  separated=[]
  for i,a in enumerate(keep):
   b=sh.union_all([t for j,t in enumerate(keep) if j!=i])
   if a.distance(b)<minwall:
    a=a.difference(b.buffer(minwall+.13)).buffer(-r).buffer(r)
   separated.extend([q for q in polys(a) if q.area>20])
  keep=separated
 keep=sorted(keep,key=lambda o:o.centroid.coords[0])
 # smooth using equal arclength, then independently check clearances
 curves=[];regions=[]
 for t in keep:
  rim=t.exterior;n=max(16,round(rim.length/.90))
  q=sh.get_coordinates(sh.line_interpolate_point(rim,np.arange(n)*(rim.length/n)))
  q=gaussian_filter1d(q,.85,axis=0,mode='wrap')
  # Hermite spans of a C2 spline, degree 3. Breaking the long periodic curve
  # into short analytic Bezier arcs also improves OCCT mass integration.
  spl=CubicSpline(np.arange(n+1),np.vstack([q,q[0]]),bc_type='periodic')
  times=np.linspace(0,n,1+max(16,round(rim.length/2.7)))
  spans=[]
  for a,b in zip(times,times[1:]):
   v=(b-a)/3
   ctrls=[spl(a),spl(a)+v*spl(a,1),spl(b)-v*spl(b,1),spl(b)]
   spans.append(cq.Edge.makeBezier([V(x,-1,z) for x,z in ctrls]))
  wire=cq.Wire.assembleEdges(spans)
  region=Polygon(A([p.toTuple() for p in wire.sample(400)[0]])[:,::2])
  assert region.is_valid
  regions.append(region);curves.append(wire)
 inner=section(p)[1].boundary
 wall=min([a.distance(inner) for a in regions]+[a.distance(b) for i,a in enumerate(regions) for b in regions[:i]]+[999.])
 assert wall>minwall-.30,(wall,p,arm,key)
 return curves,regions,wall
def core(p,height,rim=1.48,shoulder=26):
 # rebuild the free section from the real shoulder/elbow fork section at y=12
 w,profile=section(p)
 s=cq.Solid.extrudeLinear(w,[],V(0,height,0)).translate((0,-12,0))
 end=[e for e in s.Edges() if abs(e.Center().y)<1e-5 or abs(e.Center().y-height)<1e-5]
 end=[e for e in end if abs(e.Center().x-X0)>.01 and abs(e.Center().x-X1)>.01]
 s=s.fillet(rim,end)
 if height>24.01:
  win=prism([(X0-1,-1),(X0-1,24),(X0+1,24),(-8,height),(shoulder,height),(X1-1,24),(X1+1,24),(X1+1,-1)],'z',-34,34)
  # gently blend the lifted top chord
  ed=[e for e in win.Edges() if e.Length()>67.9 and e.Center().y>23.9 and X0<e.Center().x<X1]
  win=win.fillet(4.0,ed)
  s=s.intersect(win)
 return solid(s)
HT={'C':29.0,'D':27.5,'E':30.0,'G':27.5,'H':25.8,'I':28.0,'J':27.0}
THIN={'G':('E',2.50,1.48,.66),'H':('E',2.40,1.50,.77),'I':('C',2.50,1.48,.73),'J':('E',2.30,1.45,.82)}
HT.update(K=26.8,L=27.2,M=27.5,N=28.0)
THIN.update(K=('E',2.36,1.46,.76),L=('C',2.27,1.45,.86),M=('E',2.23,1.50,.835),N=('E',2.18,1.45,.91))
FLOORS={'K':1.2,'L':1.,'M':1.4,'N':1.6}
HT.update(P=27.2,Q=26.8,R=26.4,S=28.2)
THIN.update(P=('E',2.28,1.56,.815),Q=('C',2.22,1.55,.88),R=('E',2.20,1.45,.78),S=('E',2.23,1.5,.85))
FLOORS.update(P=1.2,Q=.8,R=.8,S=1.2)
GRADE={'P':(.22,2.4),'Q':(.08,3.15),'R':(.13,2.6),'S':(.105,3.0)}
def root_rib(p,ht,rise,side,thick=9.15):
 # Local cord on the powered cheek, away from the horn, all screw pockets,
 # cable hooks and motor sweep. It blends the crown into the proximal arc.
 z=25.00 if p=='upper' else 24.35
 sign=side if p=='upper' else -side
 z0,z1=sorted((sign*(z-thick*.5),sign*(z+thick*.5)))
 y=24.+rise
 # Begin beyond x=46.1 so no roof or support is formed over a SIMP pocket.
 path=[(46.80,21.55),(46.80,24.0),(52.2,y),(56.5,y-.12),(65.05,23.14),(65.05,21.55)]
 rib=prism(path,'z',z0,z1)
 ed=[e for e in rib.Edges() if e.geomType()=='LINE' and abs(e.Length()-thick)<.005 and e.Center().y>24.9 and e.Center().x>29.]
 if ed:rib=rib.fillet(3.,ed)
 ed=[e for e in rib.Edges() if abs(e.Center().z-z0)<.001 or abs(e.Center().z-z1)<.001]
 ed=[e for e in ed if e.Center().y>24. and e.Center().x>28.]
 if ed:rib=rib.fillet(1.05,ed)
 return go(solid(rib),norm(p))
ENHANCED={
 'T':('BB','BB',0.,0.), # Matching functional reference, both arms
 'U':('NK','RR',0.,0.),
 'V':('NK','RR',5.35,0.),
 'W':('SS','PP',5.80,0.),
 'X':('JJ','JJ',6.20,3.85),
 'Y':('SL','SJ',5.0,0.)
}
def enhanced(p,arm,key):
 from horns import drill,entrance
 from casefix import apply
 from plugrelief import apply_clearance
 f,l,up,low=ENHANCED[key];sub=(f if arm=='F' else l)[0 if p=='upper' else 1]
 s=getlink(p,arm,sub).copy()
 if up:
  rib=root_rib(p,HT[sub],up,1)
  s=solid(s.fuse(rib))
 if low:
  rib=root_rib(p,HT[sub],low,-1,6.0)
  s=solid(s.fuse(rib))
 return entrance(p,apply_clearance(p,apply(p,drill(p,s))))
def rebuild(p,arm,key='C',height=None,check=True):
 if key in ENHANCED:return enhanced(p,arm,key)
 if key=='A':return stock(p)
 if key=='B':return route(trimmed(p),p,arm)
 if height is None:height=HT[key]
 web=core(p,height,.78 if key in FLOORS else 1.05 if key in THIN else 1.48,37 if key in FLOORS else 26)
 spec=THIN.get(key,(key,))
 if p=='fore' and arm=='F' and key in ['P','R','S']:spec=('C',spec[1],spec[2],spec[3])
 wires,regions,wall=windows(p,arm,*spec)
 dy=(1+FLOORS[key]) if key in FLOORS else 0.
 cutters=[cq.Solid.extrudeLinear(w,[],V(0,height+2,0)).translate((0,dy,0)) for w in wires]
 if key in GRADE:
  val,margin=GRADE[key]
  through,inside,skirt=windows(p,arm,spec[0],2.15,1.65,val,sh.union_all(regions).buffer(-margin))
  cutters.extend([cq.Solid.extrudeLinear(w,[],V(0,dy+.5,0)) for w in through])
  print('graded floor',key,[round(t.area,2) for t in inside],flush=True)
 middle=web if key in THIN else solid(web.cut(*cutters))
 outer=go(trimmed(p),inv(norm(p))).cut(box(X0,X1,-4,40,-40,40))
 s=solid(outer.fuse(middle).clean())
 s=route(go(s,norm(p)),p,arm)
 if key in THIN:s=solid(s.cut(*[go(t,norm(p)) for t in cutters]))
 if check:
  m=mesh(s)
  print(p,arm,key,'openings',[round(v.area,1) for v in regions],round(wall,3),'vol',round(s.Volume(),1),'area',round(s.Area(),1),'mesh',len(m.faces),m.is_volume,flush=True)
  assert m.is_volume and abs(m.volume/s.Volume()-1)<.003
 return s
def linkpath(p,arm,key):
 path=TMP/'links';path.mkdir(exist_ok=True)
 return path/(arm+'_'+p+'_'+key+'.brep')
@lru_cache(None)
def getlink(p,arm,key):
 path=linkpath(p,arm,key)
 if path.exists():return solid(cq.Shape.importBrep(str(path)))
 s=rebuild(p,arm,key)
 s.exportBrep(str(path))
 return s
def record(p,arm,key):
 s=rebuild(p,arm,key)
 path=linkpath(p,arm,key);s.exportBrep(str(path))
 print(path.name,round(s.Volume()),mesh(s).is_volume,flush=True)
if __name__=='__main__':
 arm,p=sys.argv[1:3]
 for key in sys.argv[3:] or ['B','C','D','E']:record(p,arm,key)
