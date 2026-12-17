"""AABB tree for non-adjacent mesh triangle intersections, in-process.
Moller-Trumbore segment test. Coplanar pairs are handled with projected edges.
This geometric diagnostic is independent of OCCT's shape validity check.
"""
import numpy as np
A=np.asarray
class Tree:
 def __init__(self,tris):
  self.tris=tris
  lo=tris.min(axis=1);hi=tris.max(axis=1)
  c=.5*(lo+hi)
  x=np.clip(((c-c.min(axis=0))/np.maximum(np.ptp(c,axis=0),.000001)*(2**20-1)),0,2**20-1).astype('int64')
  code=np.zeros(len(c),dtype='int64')
  for i in range(20):
   for j in range(3):
    code|=((x[:,j]>>i)&1)<<(3*i+j)
  self.index=np.argsort(code)
  self.depth=[(lo[self.index],hi[self.index])]
  while len(lo)>1:
   a,b=self.depth[-1]
   lo=np.minimum(a[0:len(a)//2*2:2],a[1::2])
   hi=np.maximum(b[0:len(a)//2*2:2],b[1::2])
   if len(a)%2:lo=np.vstack((lo,a[-1]));hi=np.vstack((hi,b[-1]))
   self.depth.append((lo,hi))
 def overlap(self):
  u=v=A([0],dtype='int32')
  for lo,hi in self.depth[-2::-1]:
   p=u*2;q=v*2
   i=np.concatenate([p,p,p+1,p+1]);j=np.concatenate([q,q+1,q,q+1])
   f=(i<=j)&(j<len(lo))
   i=i[f];j=j[f]
   for a,b in zip(lo.T,hi.T):
    good=(a[i]<=b[j])&(a[j]<=b[i]);i=i[good];j=j[good]
   u,v=i,j
  f=u!=v;return self.index[u[f]],self.index[v[f]]
def dot(a,b):return np.einsum('ij,ij->i',a,b)
def pierce(a,b):
 # b edges vs a face
 x=a[:,0];e1=a[:,1]-x;e2=a[:,2]-x
 found=np.zeros(len(a),dtype=bool)
 for j in range(3):
  y=b[:,j];d=b[:,(j+1)%3]-y
  M=np.cross(d,e2);deter=dot(e1,M)
  ok=abs(deter)>1e-12
  scale=1./np.where(ok,deter,1.)
  H=y-x
  u=dot(H,M)*scale;N=np.cross(H,e1)
  v=dot(d,N)*scale
  t=dot(e2,N)*scale
  found|=ok&(u>=-1.e-8)&(v>=-1.e-8)&(u+v<=1+1.e-8)&(t>=-1.e-8)&(t<=1+1.e-8)
 return found
def colliding(m):
 faces=m.faces;ar=m.triangles
 i,j=Tree(ar).overlap()
 keep=np.ones(len(i),dtype=bool)
 for x in faces.T:
  for y in faces.T:keep&=x[i]!=y[j]
 i=i[keep];j=j[keep]
 pairs=[]
 for start in range(0,len(i),50000):
  u,v=i[start:start+50000],j[start:start+50000]
  a,b=ar[u],ar[v]
  hit=pierce(a,b)|pierce(b,a)
  # Search coplanar overlaps in the face planes by the separating-axis theorem.
  na=m.face_normals[u];nb=m.face_normals[v]
  # Very long planar facets can have a non-zero scalar triple product
  # at double precision. Project all coplanar pairs, including apparent
  # edge hits. A plane-side comparison alone loses accuracy there.
  par=(abs(dot(na,nb))>1.-1.e-12)&(abs(dot(na,a[:,0]-b[:,0]))<1.e-8)
  if par.any():
   c,d=a[par],b[par];n=na[par]
   flag=np.ones(len(n),dtype=bool)
   for tri in [c,d]:
    for l in range(3):
     axis=np.cross(n,tri[:,l]-tri[:,(l+1)%3])
     f=np.einsum('ijk,ik->ij',c,axis);g=np.einsum('ijk,ik->ij',d,axis)
     flag&=(f.min(1)<=g.max(1)+1.e-10)&(g.min(1)<=f.max(1)+1.e-10)
   hit[par]=flag
  if hit.any():pairs.append(np.array([u[hit],v[hit]]).T)
 return np.vstack(pairs) if pairs else np.empty((0,2),dtype=int)
if __name__=='__main__':
 import os,sys,time,grove,trimesh
 from pathlib import Path
 from scipy.spatial import cKDTree
 for key in sys.argv[1:]:
  p=Path(os.environ['UH_TEMP'])/'cages'/key
  if not p.suffix:p=p.with_suffix('.npz')
  times=time.monotonic()
  q=np.load(p)
  m=grove.limitmesh(q['P'],q['F'],2) if 'P' in q else trimesh.Trimesh(q['V'],q['F'],process=False)
  ix=colliding(m)
  print(key,'tri',len(m.faces),'pairs',len(ix),'time',round(time.monotonic()-times,3),flush=True)
  if not len(ix):continue
  pts=m.triangles_center[ix[:,0]]
  kd=cKDTree(pts);done=np.zeros(len(pts),bool)
  for n,p in enumerate(pts):
   if done[n]:continue
   ids=kd.query_ball_point(p,3.)
   done[ids]=True
   print(' ',len(ids),np.round(pts[ids].mean(0),2))
