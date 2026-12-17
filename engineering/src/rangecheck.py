"""Rigid-link triangle narrow phase, with explicit coupling regions and jaw variants.
The contact between an actuator's horn and the fork it drives is not classed as a collision.
"""
from packet import *
import sys,itertools,csv,time
import fcl,scipy.spatial
from scipy.stats.qmc import Sobol
from collections import defaultdict
def bvh(m):
 mod=fcl.BVHModel();mod.beginModel(len(m.vertices),len(m.faces))
 mod.addSubModel(np.array(m.vertices,dtype=np.float64),np.array(m.faces,dtype=np.int32))
 mod.endModel()
 return mod
def ft(tr):return fcl.Transform(np.array(tr[:3,:3]),np.array(tr[:3,3]))
def hit(o,p):
 return fcl.collide(o,p,fcl.CollisionRequest(num_max_contacts=1,enable_contact=False),fcl.CollisionResult())>0
def gap(o,p,ends=False):
 result=fcl.DistanceResult()
 d=fcl.distance(o,p,fcl.DistanceRequest(enable_nearest_points=ends),result)
 return (d,np.array(result.nearest_points)) if ends else d
class Item:
 def __init__(self,m):
  self.m=m;self.mod=bvh(m);self.o=fcl.CollisionObject(self.mod)
  self.box0=m.bounding_box.vertices.copy()
  self.update(np.eye(4))
 def update(self,tr):
  self.tr=tr;self.o.setTransform(ft(tr))
  v=pts(tr,self.box0);self.b0=v.min(axis=0);self.b1=v.max(axis=0)
 def lower(self,other):return max(0.,np.max(self.b0-other.b1),np.max(other.b0-self.b1))
 def distance(self,other):return gap(self.o,other.o)
 def contact(self,other):return self.lower(other)<1e-6 and hit(self.o,other.o)
def cutdrive(m,id):
 # Delete only the cylindrical contact and screw-head regions. Keep the case and ears.
 # All dimensions are in the joint's zero frame.
 d=inv(J[id]);a=m.copy();v=pts(d,m.vertices)
 inside=(np.hypot(v[:,0],v[:,1])<10.85)&((v[:,2]<2.85)|(v[:,2]>33.7))
 a.update_faces(~inside[a.faces].any(axis=1));a.remove_unreferenced_vertices()
 return a
def compound(items):
 return tm.util.concatenate(list(items))
def shape_hull(m):
 v=np.array(m.vertices);return v[scipy.spatial.ConvexHull(v).vertices]
class Robot:
 def __init__(self,arm,key='final',width=41.,data=None):
  if data is None:data=read(arm,key)
  self.arm=arm;self.key=key;self.width=width;self.data=data
  full=linkmeshes(data,width)
  self.parts=full;self.link=[];self.masked=[];self.nocase=[];self.grps=[];self.hull=[];self.stock={}
  for n in range(7 if arm=='L' else 6):
   ids=[k for k,d in data.items() if d['node']==n]
   self.grps.append(ids)
   body=Item(compound(full[k] for k in ids))
   self.link.append(body);self.hull.append(shape_hull(body.m))
   mid=arm+'M'+str(n+1)
   self.nocase.append(Item(compound(full[k] for k in ids if k!=mid)) if mid in ids else body)
   if mid in ids:
    mc=cutdrive(full[mid],n+1)
    self.stock[mid]=mc
    mm=Item(compound(mc if k==mid else full[k] for k in ids))
   else:mm=body
   self.masked.append(mm)
  self.count=len(self.link)
  self.name_key={k:Item(v) for k,v in full.items()}
  self.mask_key={k:Item(v) for k,v in self.stock.items()}
 def indices(self,i,j,mat,trim=True):
  out=[]
  for k in self.grps[i]:
   o=(self.mask_key.get(k,self.name_key[k]) if trim else self.name_key[k])
   o.update(np.eye(4))
   for m in self.grps[j]:
    p=self.name_key[m];p.update(mat)
    if o.contact(p):out.append((k,m))
  return out
 def adjacent(self,j,step=1.,lim=None,trim=True,getgap=False):
  a,b=LIMIT[j-1] if lim is None else lim
  ag=np.unique(np.r_[np.arange(a,b+.0001,step),b,0.])
  ph=self.masked[j-1] if trim else self.nocase[j-1]
  ph.update(np.eye(4));ch=self.link[j]
  passed=[];gaps=[];issues=defaultdict(list)
  for v in ag:
   tr=J[j]@R('z',v);ch.update(tr)
   if ph.contact(ch):
    for k,l in self.indices(j-1,j,tr,trim):
     if not trim and k==self.arm+'M'+str(j):continue
     issues[k,l].append(v)
    gaps.append(0.)
   else:
    passed.append(v)
    gaps.append(ph.distance(ch) if getgap else np.nan)
  return ag,gaps,issues
 def nonadj(self,q,dist=False,min_gap=0.,describe=False):
  ns=fk(q)
  for ij,o in enumerate(self.link):o.update(ns[ij])
  out=[]
  for j in range(2,self.count):
   for i in range(j-1):
    a,b=self.link[i],self.link[j]
    if a.lower(b)>min_gap:continue
    if a.contact(b):d=0.
    elif dist or min_gap>0.:
     d=a.distance(b)
     if d>min_gap:continue
    else:continue
    pairs=self.indices(i,j,inv(ns[i])@ns[j],False) if describe and d<1e-6 else []
    out.append((i,j,d,pairs))
  return out
 def table(self,q):
  ns=fk(q)
  return np.array([(h@t[2,:3]).min()+t[2,3] for h,t in zip(self.hull,ns)])
def intervals(angles,step):
 ar=np.array(sorted(angles));g=np.where(np.diff(ar)>step*1.01)[0]+1
 return [(round(x[0],3),round(x[-1],3)) for x in np.split(ar,g) if len(x)]
if __name__=='__main__':
 a,k=sys.argv[1:3];r=Robot(a,k,82.)
 print('robot',a,k,flush=True)
 for j in range(1,r.count):
  t=time.time();step=2.
  ag,gaps,issues=r.adjacent(j,step,[-20,115] if j==6 else None)
  print(j,'t',round(time.time()-t,2),[(k,intervals(v,step)) for k,v in issues.items()],flush=True)
 for q in ([0]*6,[0,76.03,-73.82,-2.21,2.789,35],[0,0,4,85,2.789,36],[0,-55,86,59,0,5]):
  print(q,r.table(q).round(2),r.nonadj(q,True,1.,True),flush=True)
