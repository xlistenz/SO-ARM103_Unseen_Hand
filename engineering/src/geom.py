"""Small functions operating on OCCT solids in mm. Transform arrays use column vectors."""
from cache_step import *
from scipy.spatial.transform import Rotation as Rot
from OCP.gp import gp_Trsf
import trimesh as tm
A=np.asarray
V=cq.Vector
def T(*a):
 t=np.eye(4);t[:3,3]=a if len(a)==3 else a[0];return t
def R(ax,deg):
 t=np.eye(4);t[:3,:3]=Rot.from_euler(ax,deg,degrees=True).as_matrix();return t
def rr(x=(1,0,0),y=(0,1,0),z=None,p=(0,0,0)):
 t=T(p);t[:3,:3]=A([x,y,np.cross(x,y) if z is None else z]).T;return t
def inv(m):return np.linalg.inv(m)
def rotate(p,axis,deg):return T(p)@R(axis,deg)@T(-A(p))
def pts(m,vs):return A(vs)@m[:3,:3].T+m[:3,3]
def loc(m):
 tr=gp_Trsf();tr.SetValues(*A(m,dtype=float)[:3,:].flat)
 return cq.Location(tr)
def go(s,m):return s.moved(loc(m))
def box(x0,x1,y0,y1,z0,z1):
 assert x1>x0 and y1>y0 and z1>z0
 return cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,(x0,y0,z0))
def cyl(d,a,b):
 a=A(a);v=A(b)-a
 return cq.Solid.makeCylinder(d/2,float(np.linalg.norm(v)),tuple(a),tuple(v))
def cz(d,x,y,z0,z1):return cyl(d,(x,y,z0),(x,y,z1))
def cx(d,y,z,x0,x1):return cyl(d,(x0,y,z),(x1,y,z))
def cy(d,x,z,y0,y1):return cyl(d,(x,y0,z),(x,y1,z))
def prism(path,axis,start,end):
 # vertices are in (y,z) for x, (x,z) for y or (x,y) for z
 ix='xyz'.index(axis);a=np.insert(A(path,float),ix,float(start),axis=1);v=np.eye(3)[ix]*(end-start)
 return cq.Solid.extrudeLinear(cq.Wire.makePolygon([V(*p) for p in a],close=True),[],V(*v))
def solid(s):
 from OCP.BRepTools import BRepTools
 BRepTools.Clean_s(s.wrapped)
 k=s.Solids();assert len(k)==1 and k[0].isValid(),(len(k),[(o.Volume(),o.isValid()) for o in k]);return k[0]
def mesh(s,tol=.028,ang=.15):
 m=_triangulate(s,tol,ang)
 if not m.is_watertight or not m.is_winding_consistent:
  for t,a in [(.016,.12),(.012,.1),(.006,.075),(.024,.2)]:
   m=_triangulate(s,t,a)
   if m.is_watertight and m.is_winding_consistent:break
 return m
def _triangulate(s,tol=.028,ang=.15):
 from OCP.BRepMesh import BRepMesh_IncrementalMesh
 from OCP.BRepTools import BRepTools
 BRepTools.Clean_s(s.wrapped)
 BRepMesh_IncrementalMesh(s.wrapped,tol,False,ang,False)
 v,f=s.tessellate(tol,ang)
 m=tm.Trimesh([i.toTuple() for i in v],f,process=True)
 m.update_faces(m.nondegenerate_faces(height=1e-7))
 m.remove_unreferenced_vertices()
 return mend(m)
def mend(m):
 # Only join coincident vertices and split collinear T junctions. Never bridge a physical gap.
 m.merge_vertices(digits_vertex=6)
 m.update_faces(m.nondegenerate_faces(height=1e-7))
 m.update_faces(m.unique_faces())
 for _ in range(4):
  if m.is_watertight:break
  bad=np.flatnonzero(np.bincount(m.edges_unique_inverse)==1)
  if len(bad)==0 or len(bad)>4000:break
  bv=np.unique(m.edges_unique[bad]);pts=m.vertices[bv]
  revised={};extra=[]
  for i in np.flatnonzero(np.isin(m.edges_unique_inverse,bad)):
   f,j=divmod(i,3)
   if f in revised:continue
   a,b,c=np.roll(m.faces[f],-j)
   pa,pb=m.vertices[[a,b]];d=pb-pa
   u=(pts-pa)@d/(d@d)
   cand=np.where((u>1e-5)&(u<1-1e-5)&(np.linalg.norm(pts-pa-u[:,None]*d,axis=1)<.00001))[0]
   if len(cand)==0:continue
   seq=[a]+bv[cand[np.argsort(u[cand])]].tolist()+[b]
   revised[f]=1;extra.extend([[x,y,c] for x,y in zip(seq,seq[1:])])
  if not revised:break
  m.update_faces(~np.isin(np.arange(len(m.faces)),list(revised)));m.faces=np.vstack((m.faces,extra))
 m.remove_unreferenced_vertices()
 if not m.is_watertight:
  # Very small open loop on the exterior blending radius of SO101 shoulder motor clamp.
  # Re-tessellate this sliver only if every boundary loop spans less than 0.20 mm.
  half=m.edges[np.bincount(m.edges_unique_inverse)[m.edges_unique_inverse]==1]
  if 3<=len(half)<=18 and len(set(half[:,0]))==len(half):
   import networkx as nx
   loops=list(nx.simple_cycles(nx.DiGraph(list(map(tuple,half)))))
   if loops and sum(map(len,loops))==len(half) and max(np.linalg.norm(np.ptp(m.vertices[q],axis=0)) for q in loops)<.20:
    tris=[]
    for loop in loops:
     options=[]
     for k in range(len(loop)):
      seq=np.roll(loop,k);ff=[[seq[0],b,a] for a,b in zip(seq[1:],seq[2:])]
      na=tm.triangles.normals(m.vertices[ff])[0]
      options.append((np.min(na@na.T),ff))
     tris.extend(max(options,key=lambda x:x[0])[1])
    m.faces=np.vstack([m.faces,tris])
 return m
def summary(s):
 return pp(s)+' '+str(np.round(s.Center().toTuple(),2))
def cylinders(s,rmin=0,rmax=200,amin=0):
 seen=set()
 for f in s.Faces():
  if f.geomType()!='CYLINDER' or f.Area()<amin:continue
  from OCP.BRepAdaptor import BRepAdaptor_Surface
  cc=BRepAdaptor_Surface(f.wrapped).Cylinder();r=cc.Radius()
  if not rmin<=r<=rmax:continue
  dr=A(cc.Axis().Direction().Coord());o=A(cc.Location().Coord());p=o-dr*dr.dot(o)
  xyz=A([v.toTuple() for v in f.Vertices()])
  if len(xyz)==0:continue
  if dr[np.argmax(abs(dr))]<0:dr=-dr
  h=xyz@dr
  k=tuple(np.r_[r*2,p,dr,h.min(),h.max()].round(4))
  if k not in seen:yield k;seen.add(k)
def holes(s,rmin=0,rmax=200,amin=0,axes='xyz',filt=lambda k:True):
 def line(k):
  j=np.argmax(abs(A(k[4:7])));ax='xyz'[j]
  if ax not in axes:return
  if k[4+j]<.99999:
   print('tilt',np.round(k,3));return
  print(ax, 'Ø%6.3f @ %8.3f %8.3f | %8.3f -> %8.3f'%tuple([k[0]]+list(np.delete(k[1:4],j))+list(k[-2:])))
 for k in sorted(cylinders(s,rmin,rmax,amin)):
  if filt(k):line(k)
def projections(slist,fname,axes=['xy','xz','yz'],inch=4.7,colors=None,labels=True,step=10,scale=1.0):
 import matplotlib.pyplot as plt
 from matplotlib.ticker import MultipleLocator
 if not isinstance(slist,(list,tuple)):slist=[slist]
 fig,aa=plt.subplots(1,len(axes),figsize=(inch*len(axes),inch),squeeze=False)
 for i,s in enumerate(slist):
  for e in s.Edges():
   try:
    vv=e.sample(.08)[0] if e.geomType()!='LINE' else [e.startPoint(),e.endPoint()]
    v=A([p.toTuple() for p in vv])
   except:continue
   for ax,p in zip(aa[0],axes):
    a,b=['xyz'.index(c) for c in p]
    ax.plot(v[:,a],v[:,b],lw=.58*scale,c=(colors[i] if colors else f'C{i%10}'),alpha=.82)
 for ax,p in zip(aa[0],axes):
  ax.set_aspect('equal');ax.grid(True,lw=.3);ax.set_xlabel(p[0]);ax.set_ylabel(p[1])
  for a in [ax.xaxis,ax.yaxis]:a.set_major_locator(MultipleLocator(step))
  ax.tick_params(labelsize=7)
 fig.tight_layout();fig.savefig(str(TMP/fname),dpi=135);plt.close(fig)
