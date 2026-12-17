"""Smooth cellular frames: port graph -> closed Catmull-Clark cage -> interpolated cubic CAD.

Only polygonal data used are the editable control vertices. No mesh conversion into
triangle STEP faces. A bicubic B-spline surface covers every control face. The surface
is interpolated from analytic limit points of two or three subdivision steps; regular
lattice faces are bicubic. Extraordinary corners are approximations, not a claim of
exact Catmull-Clark at arbitrary valence. All sizes mm.
"""
import math,itertools,time,sys
from functools import lru_cache
from pathlib import Path
import numpy as np
A=np.asarray
from scipy.interpolate import make_interp_spline
import trimesh as tm
def unit(a):
 return A(a)/np.linalg.norm(a,axis=-1,keepdims=True)
def frame(tan,reference=None):
 x=unit(tan)
 if reference is None or abs(x@unit(reference))>.97:
  reference=np.eye(3)[np.argmin(abs(x))]
 z=unit(np.cross(x,reference));y=np.cross(z,x)
 return A([x,y,z])
def boxframe(angles):
 return A(angles)
def cctop(P,F):
 n=len(P);m=len(F)
 ee=F[...,None]*np.array([1,0])+np.roll(F,-1,axis=1)[...,None]*np.array([0,1])
 keys=np.sort(ee,axis=2)@np.array([n,1],np.int64)
 e,ix,cnt=np.unique(keys.ravel(),return_inverse=True,return_counts=True);ix=ix.reshape(-1,4)
 assert np.all(cnt==2),('cage non-manifold',np.unique(cnt,return_counts=True))
 AB=A([e//n,e%n]).T
 return AB,ix
def addto(v,npix,count):
 return np.stack([np.bincount(npix,weights=a,minlength=count) for a in v.T],axis=1)
def cc(P,F,limit=False):
 if limit:
  # Exact limit stencil for a Catmull-Clark mesh with all faces quadrilateral.
  # The centre has weight valence squared, edge neighbours 4, diagonals 1.
  ic=F.ravel();d=np.bincount(ic)[:,None]
  ort=addto(P[np.roll(F,1,axis=1).ravel()],ic,len(P))
  diag=addto(P[np.roll(F,2,axis=1).ravel()],ic,len(P))
  return (P*d**2+ort*4+diag)/(d*(d+5))
 E,ix=cctop(P,F)
 n,m=len(P),len(F)
 faces=P[F].mean(axis=1)
 mid=P[E].mean(axis=1)
 h=addto(np.repeat(faces,4,axis=0),ix.ravel(),len(E))
 edge=.5*mid+.25*h
 d=np.bincount(F.ravel())[:,None]
 S=addto(np.repeat(faces,4,axis=0),F.ravel(),len(P))
 T=addto(np.repeat(mid,2,axis=0),E.ravel(),len(P))
 vert=(S+2*T)/(d*d)+((d-3)/d)*P
 pts=np.vstack((vert,faces,edge));ie=ix+n+m
 # preserve UV chart axes, child index 00, 10, 11, 01.
 a,b,c,g=F.T;i,j,k,l=ie.T;r=np.arange(m)+n
 f=A([[a,i,r,l],[i,b,j,r],[r,j,c,k],[l,r,k,g]]).transpose(2,0,1).reshape(-1,4)
 return pts,f
def orient(F):
 F=np.array(F,dtype=int)
 edge={}
 for a,f in enumerate(F):
  for x,y in zip(f,np.roll(f,-1)):edge.setdefault((min(x,y),max(x,y)),[]).append((a,1 if x<y else -1))
 adj=[[] for i in range(len(F))]
 for e,b in edge.items():
  assert len(b)==2,(e,b)
  (i,p),(j,q)=b
  adj[i].append((j,-p*q));adj[j].append((i,-p*q))
 how=np.zeros(len(F),dtype=int)
 for i in range(len(F)):
  if how[i]:continue
  stack=[(i,1)]
  while stack:
   j,u=stack.pop()
   if how[j]:
    assert how[j]==u,'nonorientable'
    continue
   how[j]=u
   stack.extend([(k,u*p) for k,p in adj[j]])
 F[how<0]=F[how<0][:,::-1]
 return F
@lru_cache(None)
def uv(depth):
 ab=np.array([[0,0],[1,0],[1,1],[0,1]])
 coords=np.zeros((1,2),dtype=int)
 for k in range(depth):coords=(coords[:,None,:]*2+ab[None,:,:]).reshape(-1,2)
 coords=coords[:,None,:]+ab[None]
 return coords.reshape(-1,2).T
def subdiv(P,F,depth=2):
 for _ in range(depth):P,F=cc(P,F)
 return cc(P,F,True),F
def samples(P,F,depth=2):
 q=1+2**depth;n=len(F)
 p,f=subdiv(P,F,depth)
 patch=np.zeros((n,q,q),dtype=int)
 i,j=uv(depth);patch[:,i,j]=f.reshape(n,-1)
 return p[patch]
def limitmesh(P,F,depth=2):
 p,f=subdiv(P,F,depth)
 m=tm.Trimesh(p,np.vstack([f[:,[0,1,2]],f[:,[2,3,0]]]),process=False)
 m.fix_normals(multibody=True)
 return m
def splines(P,F,depth=2):
 U=samples(P,F,depth)
 n=U.shape[1]
 # Interpolate independently in each coordinate with not-a-knot end conditions.
 basis=make_interp_spline(np.linspace(0.,1.,n),np.eye(n),k=3)
 poles=np.einsum('ui,fijc,vj->fuvc',basis.c,U,basis.c,optimize=True)
 return poles,np.unique(basis.t,return_counts=True)
def brep(P,F,depth=2,quiet=False):
 from OCP.Geom import Geom_BSplineSurface
 from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace,BRepBuilderAPI_Sewing,BRepBuilderAPI_MakeSolid
 from OCP.TColgp import TColgp_Array2OfPnt
 from OCP.TColStd import TColStd_Array1OfInteger,TColStd_Array1OfReal
 from OCP.gp import gp_Pnt
 from OCP.BRepLib import BRepLib
 import cadquery as cq
 t=time.monotonic()
 mats,(knots,mult)=splines(P,F,depth)
 UK=TColStd_Array1OfReal(1,len(knots));UM=TColStd_Array1OfInteger(1,len(mult))
 for i,(k,r) in enumerate(zip(knots,mult),1):UK.SetValue(i,float(k));UM.SetValue(i,int(r))
 sew=BRepBuilderAPI_Sewing(1.e-6,True,True,False,False)
 n=mats.shape[1]
 pp=TColgp_Array2OfPnt(1,n,1,n)
 for M in mats:
  for i in range(n):
   for j in range(n):pp.SetValue(i+1,j+1,gp_Pnt(*M[i,j]))
  surface=Geom_BSplineSurface(pp,UK,UK,UM,UM,3,3,False,False)
  face=BRepBuilderAPI_MakeFace(surface,1e-7)
  assert face.IsDone()
  sew.Add(face.Face())
 sew.Perform()
 assert sew.NbFreeEdges()==0 and sew.NbMultipleEdges()==0,(sew.NbFreeEdges(),sew.NbMultipleEdges())
 shape=cq.Shape.cast(sew.SewedShape())
 out=[]
 for shell in shape.Shells():
  solid=BRepBuilderAPI_MakeSolid(shell.wrapped).Solid()
  assert BRepLib.OrientClosedSolid_s(solid),'open shell'
  o=cq.Shape.cast(solid)
  assert o.isValid()
  out.append(o)
 if not quiet:print('CC surfaces',len(mats),len(out),'solids',round(time.monotonic()-t,3),'s',flush=True)
 return out[0] if len(out)==1 else cq.Compound.makeCompound(out)
# Each branch port is represented by a side of the oriented control cube.
# The least-squares polar fit aligns all incident arms simultaneously.
N=np.vstack((np.eye(3),-np.eye(3)))
@lru_cache(None)
def assignment(n):
 choices=A(list(itertools.permutations(range(6),n)))
 # First index always +X. Second either +Y or -X.
 choices=choices[(choices[:,0]==0)&np.isin(choices[:,1],[1,3])]
 return choices,N[choices]
def fit(U):
 ids,nor=assignment(len(U))
 C=nor.transpose((0,2,1))@U
 a,b,c=np.linalg.svd(C)
 a[:,:,2]*=np.sign(np.linalg.det(a)*np.linalg.det(c))[:,None]
 ax=a@c
 cos=((nor@ax)*U).sum(axis=2)
 i=np.argmax(cos.sum(axis=1)+.8*cos.min(axis=1))
 return ax[i],ids[i],cos[i].min()
CORNERS=A(list(itertools.product([-1,1],repeat=3)))
def face_ids(k):
 q=np.flatnonzero(CORNERS@N[k]>0.)
 x,y,z=frame(N[k])
 return q[np.argsort(np.arctan2(CORNERS[q]@z,CORNERS[q]@y))]
Q=A([face_ids(i) for i in range(6)])
class Arbor:
 def __init__(self):
  self.nodes={};self.rays={};self.edges=[];self.P=[];self.F=[]
 def node(self,name,xyz,r,normal=None,axes=None):
  assert name not in self.nodes,name
  self.nodes[name]=(A(xyz,dtype=float),np.broadcast_to(A(r),(3,)),normal,axes);self.rays[name]=[]
  return name
 def edge(self,a,b,*via):
  assert a!=b and b not in self.rays[a]
  self.rays[a].append(b);self.rays[b].append(a)
  self.edges.append((a,b,via))
 def points(self,P):
  k=len(self.P);self.P.extend(P)
  return np.arange(k,k+len(P))
 def bridge(self,A0,B0):
  p=A(self.P)
  # Each end is wound looking outward from its own node. Connect opposite orientations.
  cand=A([np.roll(B0[::-1],k) for k in range(4)])
  best=cand[((p[A0]-p[cand])**2).sum(axis=(1,2)).argmin()]
  self.F.extend(np.stack([A0,np.roll(A0,-1),np.roll(best,-1),best],axis=1))
 def build(self,verbose=False):
  self.P=[];self.F=[]
  ports={};edge_rays={}
  def via_point(q,x,y):return A(q[0]) if np.ndim(q[0]) else x+(y-x)*q[0]
  for a,b,via in self.edges:
   x,y=self.nodes[a][0],self.nodes[b][0]
   edge_rays[a,b]=via_point(via[0],x,y) if len(via) else y
   edge_rays[b,a]=via_point(via[-1],x,y) if len(via) else x
  err={}
  for key,(x,r,normal,axes) in self.nodes.items():
   adj=self.rays[key]
   n=len(adj);assert n>=1 and n<=6,(key,n)
   U=unit(A([edge_rays[key,j]-x for j in adj]))
   if n==2 and (U[0]@U[1]<-.64):
    basis=frame(U[0]-U[1],normal) if axes is None else A(axes)
    ring=self.points(x+(CORNERS[Q[0]]*[0.,r[1],r[2]])@basis)
    ports[key,adj[0]]=ring;ports[key,adj[1]]=ring[::-1]
    continue
   if axes is not None:
    ax=A(axes);ids=np.argmax(U@(N@ax).T,axis=1)
    assert len(set(ids))==n,(key,ids)
    co=np.max(U@(N@ax).T,axis=-1).min()
   elif n==1:ax=frame(U[0],normal);ids=[0];co=1.
   else:ax,ids,co=fit(U)
   err[key]=round(np.degrees(np.arccos(np.clip(co,-1,1))),2)
   ix=self.points(x+(CORNERS*r)@ax)
   for j,i in zip(adj,ids):ports[key,j]=ix[Q[i]]
   for i in set(range(6))-set(ids):self.F.append(ix[Q[i]])
  self.err=err
  self.rings={}
  if verbose:print('max deviation from joint ports',sorted(err.items(),key=lambda z:-z[1])[:8])
  for a,b,via in self.edges:
   x,y=self.nodes[a][0],self.nodes[b][0]
   fa=ports[a,b];fb=ports[b,a]
   self.rings[(a,b)]=[fa]
   if via:
    p=A(self.P)
    path=[p[fa].mean(axis=0)]+[via_point(v,x,y) for v in via]+[p[fb].mean(axis=0)]
    for i,v in enumerate(via,1):
     ax=unit(unit(path[i]-path[i-1])+unit(path[i+1]-path[i]))
     ref=p[fa[0]]-p[fa[1]] if len(v)<3 else v[2]
     q=frame(ax,ref);r=np.broadcast_to(A(v[1]),(2,))
     verts=self.points(path[i]+(CORNERS[Q[0],1:]*r)@q[1:])
     self.rings[(a,b)].append(verts)
     self.bridge(fa,verts[::-1]);fa=verts;p=A(self.P)
   self.bridge(fa,fb)
   self.rings[(a,b)].append(fb)
  self.points3=A(self.P);self.faces=orient(self.F)
  cctop(self.points3,self.faces)
  return self.points3,self.faces
 def mesh(self,depth=2):return limitmesh(self.points3,self.faces,depth)
 def solid(self,depth=2):return brep(self.points3,self.faces,depth)
def demo():
 a=Arbor()
 for k,x,y,z,d in [('a',-15,0,0,3.3),('b',0,0,-.5,2.9),('c',12,9,1.9,2.6),('d',12,-9,1.8,2.6),('e',25,0,0,3.2)]:
  a.node(k,(x,y,z),d)
 for j,k in [('a','b'),('b','c'),('b','d'),('c','e'),('d','e')]:
  a.edge(j,k,(.5,1.95))
 a.build(True)
 m=a.mesh(3)
 print(m,m.is_volume,m.euler_number,m.volume)
 s=a.solid()
 from geom import mesh,solid
 import cadquery as cq
 m=mesh(s)
 print('OCC',s.Volume(),m.volume,m.is_volume)
if __name__=='__main__':demo()
