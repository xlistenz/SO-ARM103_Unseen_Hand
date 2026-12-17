"""Triangle mesh proximity and Boolean region checks. Tiny signed overlaps indicate digitisation error or press fits."""
from rig import *
import itertools,time,fcl
import manifold3d as ml
def mf(m):
 return ml.Manifold(ml.Mesh(np.array(m.vertices,np.float32),np.array(m.faces,np.uint32)))
def transform(s,tr):return s.transform(tr[:3,:])
def polyfit(a,b):
 if not isinstance(a,ml.Manifold):a=mf(a)
 if not isinstance(b,ml.Manifold):b=mf(b)
 p=a^b
 if p.status()!=ml.Error.NoError:return np.nan,[]
 if p.is_empty():return 0,[]
 return p.volume(),np.asarray(p.bounding_box()).reshape((2,3))
def bvh(m):
 model=fcl.BVHModel();model.beginModel(len(m.vertices),len(m.faces))
 model.addSubModel(np.array(m.vertices,dtype=np.float64),np.array(m.faces,dtype=np.int32))
 model.endModel()
 return model
def ft(tr):return fcl.Transform(np.array(tr[:3,:3]),np.array(tr[:3,3]))
def obj(mesh,tr):return fcl.CollisionObject(bvh(mesh),ft(tr))
def collide(o,p):
 return fcl.collide(o,p,fcl.CollisionRequest(num_max_contacts=1,enable_contact=False),fcl.CollisionResult())>0
def distance(o,p,return_ends=False):
 result=fcl.DistanceResult()
 d=fcl.distance(o,p,fcl.DistanceRequest(enable_nearest_points=return_ends),result)
 return (d,result.nearest_points) if return_ends else d
def pairs(parts,q,cut=.18,detail=False):
 nodes=fk(q)
 world={k:v.world(nodes) for k,v in parts.items()}
 mfs={k:transform(mf(v.mesh()),world[k]) for k,v in parts.items()}
 models={k:obj(v.mesh(),world[k]) for k,v in parts.items()}
 boxes={k:np.asarray(m.bounding_box()).reshape((2,3)) for k,m in mfs.items()}
 for k,m in mfs.items():
  if m.status()!=ml.Error.NoError:print('mesh error',k,m.status(),flush=True)
 for i,j in itertools.combinations(parts,2):
  a,b=boxes[i],boxes[j]
  if (np.minimum(a[1],b[1])<np.maximum(a[0],b[0])-cut).any():continue
  if parts[i].node==parts[j].node==5 and i[0]=='F' and i not in ['F40','F41'] and not detail:continue
  c=collide(models[i],models[j])
  if not c:
   d=distance(models[i],models[j])
   if d<=cut and detail:print('gap',i,j,round(d,4))
   continue
  vol,b=polyfit(mfs[i],mfs[j])
  if vol>1e-5 or detail:print('x',i,j,round(vol,5),np.round(b,2).tolist() if vol>0 else [],flush=True)
if __name__=='__main__':
 for arm in ['L','F']:
  print('ARM',arm,flush=True);parts=assembly(arm,sys.argv[1] if len(sys.argv)>1 else 'raw')
  pairs(parts,[0]*6)
  print('TIME',time.ctime(),flush=True)
