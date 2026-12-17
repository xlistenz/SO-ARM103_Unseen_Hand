"""Editable Studio zones. All cuboids below are expressed in mm in the same
normalised coordinates used in CAD. An infill modifier is never an extra printed body."""
import numpy as np
import trimesh as tm
def region(label,extent,orient,kind='modifier_part',**settings):
 e=np.asarray(extent,dtype=float).reshape((3,2))
 m=tm.creation.box(extents=e[:,1]-e[:,0]).apply_translation(np.mean(e,axis=1))
 return dict(label=label,mesh=m.apply_transform(orient),kind=kind,fields=settings)
def zones(k,src,scheme=''):
 if not scheme:return []
 arm=k[0];code=k[1:3]
 if code=='60' and arm=='F':
  return [region('Guide lock '+side,[u,v,-24.,24.,-8.,.35],src,wall_loops=7,sparse_infill_density='45%') for side,u,v in [('left',-64.,-51.25),('right',51.25,64.)]]
 assert code in ('20','30'),k
 fore=code=='30'
 ori=src.copy()
 if fore:ori=src@np.array([[1.,0.,0.,0.],[0.,-1.,0.,-20.],[0.,0.,-1.,0.],[0.,0.,0.,1.]])
 # Local drive cheek. The idler cheek carries little torque around its free axis.
 D=-1 if fore else 1
 boxes=[]
 def add(label,u,r,h,z,w,p,pattern='gyroid'):
  i,j=sorted([z[0]*D,z[1]*D])
  boxes.append(region(label,[u,r,.0,h,i,j],ori,wall_loops=w,sparse_infill_density=str(p)+'%',sparse_infill_pattern=pattern))
 if scheme in ('Z1','Z3','Z5','Z7','Z8','Z9'):
  add('Horn and fork root',38.,76.6,31.2,[15.8,30.2],8,62)
 if scheme in ('Z2','Z4','Z6','ZA','ZB'):
  add('Driven fork and outer chord',12.8,76.6,33.45,[13.1,30.2],7,58)
 if scheme in ('Z3','Z4','Z5','Z6','Z8','ZA'):
  add('Case to lattice transition',-30.9,-11.48,30.25,[-29.82,29.82],7,54)
 if scheme in ('Z9','ZB'):
  add('Tie in on drive side',-31.3,-11.9,31.4,[10.5,30.2],7,55)
 return boxes
def process(k,scheme):
 if k[:3]=='F60':return dict(wall_loops=4,sparse_infill_density='24%')
 if scheme in ('Z5','Z6','Z7'):return dict(wall_loops=4,sparse_infill_density='20%')
 if scheme in ('Z8','Z9','ZA','ZB'):return dict(wall_loops=6,sparse_infill_density='25%')
 return dict(wall_loops=5,sparse_infill_density='27%')
