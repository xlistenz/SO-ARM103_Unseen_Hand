"""OCCT construction helpers. Round corners in section before extrusion."""
from design import *
import cadquery as cq
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.gp import gp_Trsf
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopLoc import TopLoc_Location
from OCP.BRep import BRep_Tool
from OCP.TopAbs import TopAbs_REVERSED
from OCP.BRepTools import BRepTools
def exactvol(s):
 g=GProp_GProps()
 BRepGProp.VolumePropertiesGK_s(s.wrapped,g,1e-6,True,True,False,False)
 return g.Mass()
def ensure(s,tag='solid'):
 if not s.isValid() or len(s.Solids())!=1:raise ValueError((tag,s.isValid(),len(s.Solids())))
 return s.Solids()[0]
def move(s,t):
 tr=gp_Trsf()
 tr.SetValues(*A(t[:3,:]).flatten().tolist())
 return cq.Shape.cast(BRepBuilderAPI_Transform(s.wrapped,tr,True).Shape())
def block(x0,x1,y0,y1,z0,z1):
 return cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,(x0,y0,z0))
def loc3(p,axis,h):
 return np.insert(A(p,dtype=float),axis,float(h)).tolist()
def vec(axis,d):
 return cq.Vector(*(np.eye(3)[axis]*d))
def fil2(P,axis,h):
 # tangencies of consecutive line segments and the internal circular arc at each vertex
 pts=np.array([a[:2]for a in P],float);r=np.array([a[2] if len(a)>2 else 0. for a in P])
 a=np.roll(pts,1,axis=0)-pts;b=np.roll(pts,-1,axis=0)-pts
 la,lb=[np.linalg.norm(w,axis=1) for w in (a,b)]
 a/=la[:,None];b/=lb[:,None]
 th=np.arccos(np.clip((a*b).sum(1),-1.,1.))*.5
 d=r/np.tan(th)
 assert ((d+np.roll(d,1))<la-1e-6).all(),[(P[i],d[i],P[i-1],d[i-1],la[i]) for i in np.where((d+np.roll(d,1))>=la-1.e-6)[0]]
 start=pts+a*d[:,None];end=pts+b*d[:,None]
 vs=(a+b)/np.maximum(np.linalg.norm(a+b,axis=1)[:,None],1.e-8)
 mid=pts+vs*(r*(1/np.sin(th)-1))[:,None]
 xyz=lambda p:cq.Vector(*loc3(p,axis,h))
 e=[]
 for i in range(len(P)):
  e.append(cq.Edge.makeLine(xyz(end[i-1]),xyz(start[i])))
  if r[i]>.00001:e.append(cq.Edge.makeThreePointArc(*[xyz(w[i])for w in (start,mid,end)]))
 return cq.Wire.assembleEdges(e)
def prism(P,axis,low,high):
 return cq.Solid.extrudeLinear(fil2(P,axis,low),[],vec(axis,high-low))
def smooth(P,axis,a,b):
 w=cq.Wire.assembleEdges([cq.Edge.makeSpline([cq.Vector(*loc3(p,axis,a))for p in P],periodic=True,tol=1.e-7)])
 return cq.Solid.extrudeLinear(w,[],vec(axis,b-a))
def mirrorpart(s):return s.mirror('YZ')
def add(s,*stuff):
 return ensure(s.fuse(*stuff).clean(),'union')
def holes(s,*stuff):
 return ensure(s.cut(*stuff).clean(),'subtract')
def blend(s,rad,select,name='',optional=False):
 edges=[e for e in s.Edges() if select(e)]
 if not edges:
  if optional:return s
  raise ValueError(('no edges',name))
 try:return ensure(s.fillet(rad,edges),name)
 except Exception as ex:
  if optional:
   print('fillet skipped',name,round(rad,3),len(edges),str(ex)[:60],flush=True);return s
  print(name,rad,len(edges),[np.round(e.Center().toTuple(),2).tolist() for e in edges[:8]]);raise
def planar(s,axis,a,b,rad,name='',optional=False):
 def match(e):
  box=e.BoundingBox()
  return [box.xlen,box.ylen,box.zlen][axis]<1e-4 and min(abs(e.Center().toTuple()[axis]-t)for t in [a,b])<1.e-4
 return blend(s,rad,match,name,optional)
def from_step(f):
 return cq.importers.importStep(str(f)).val()
def mesh(s,tol=.020,ang=.125):
 # Absolute chord tolerance in mm
 BRepTools.Clean_s(s.wrapped)
 BRepMesh_IncrementalMesh(s.wrapped,tol,False,ang,False).Perform()
 vv=[];tt=[];of=0
 for face in s.Faces():
  loc=TopLoc_Location()
  poly=BRep_Tool.Triangulation_s(face.wrapped,loc)
  xf=loc.Transformation()
  vs=np.array([poly.Node(i+1).Transformed(xf).Coord()for i in range(poly.NbNodes())])
  ff=np.array([poly.Triangle(i+1).Get()for i in range(poly.NbTriangles())],dtype='int32')-1
  if face.wrapped.Orientation()==TopAbs_REVERSED:ff=ff[:,::-1]
  vv.append(vs);tt.append(ff+of);of+=len(vs)
 out=tm.Trimesh(np.vstack(vv),np.vstack(tt),process=False)
 out.merge_vertices(digits_vertex=6);out.update_faces(out.nondegenerate_faces(height=1.e-8));out.remove_unreferenced_vertices()
 return out
def export(s,f,tol=.016,ang=.126):
 s=ensure(s,f)
 f=Path(f);f.parent.mkdir(exist_ok=True,parents=True)
 s.exportStep(str(f.with_suffix('.step')),write_pcurves=True,precision_mode=1)
 m=mesh(s,tol,ang)
 m.export(str(f.with_suffix('.stl')))
 print(f.name,'CAD',round(exactvol(s),3),'STL',len(m.faces),m.is_volume,m.body_count,round(m.volume,3),'box',np.round(m.bounds,2),flush=True)
 return m
