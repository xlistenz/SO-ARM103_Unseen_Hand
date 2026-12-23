"""Nominal fit, guaranteed projection bounds for moving jaws and sensitivity of sight lines."""
from motion import *
def projected(m,axis):
 pos=m.vertices@axis
 return float(pos.min()),float(pos.max())
def min_r(m):
 # If the origin is inside a projected triangle the whole arm would be on the pinion.
 p=m.triangles[:,:,:2];q=np.roll(p,-1,axis=1)
 cross=p[:,:,0]*q[:,:,1]-p[:,:,1]*q[:,:,0]
 inside=(cross.min(1)>1.e-10)|(cross.max(1)<-1.e-10)
 if inside.any():return 0.
 d=q-p
 t=np.clip(-(d*p).sum(2)/np.maximum((d*d).sum(2),1.e-11),0.,1.)
 return float(np.linalg.norm(p+t[:,:,None]*d,axis=2).min())
def moving(stuff,arm):
 # Jaw components move purely along X. The pinion is a rigid rotation about G.Z.
 out={};pin={}
 R0=min(min_r(m) for m in stuff.values())
 for k,m in arm.items():
  if k in ('F61','F6horn','F6screw'):
   pin[k]=R0-float(np.linalg.norm(m.vertices[:,:2],axis=1).max());continue
  if k[:3] not in ['F62','F63','F64']:continue
  scores={}
  for name,n in stuff.items():
   # Exact interval distance on both Y and Z. An XYZ-axis aligned outer bound.
   delta=np.maximum(0.,np.maximum(n.bounds[0]-m.bounds[1],m.bounds[0]-n.bounds[1]))
   scores[name]=float(np.linalg.norm(delta[1:]))
  kk=min(scores,key=lambda key:scores[key]);out[k]=[scores[kk],kk]
 print('jaws',out,'pinion',pin,flush=True)
 return dict(jaw_YZ_separation_bound=out,pinion_radial_bound=pin,r_mount_min=R0)
