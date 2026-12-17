"""Extraction path with wires in situ. Validate only after releasing snap fingers.
Coordinates (mm, degrees) are (-local X, +local Z, -rotation about local Y).
The clamped board or desk cannot be moved during this test.
"""
from peel import *
import csv
returns=[[0,0,0],[.16,2.23,4],[3,2.9,6],[8,3.2,7],[16,3.2,8],[22,3.2,8],[30,6,0],[53,8,0]]
wrist=[[0,0,0],[0,2.5,0],[10.85,18,0],[20.65,32,0],[37.45,56,0]]
def samples(route,radius,step):
 for i,(a,b) in enumerate(zip(route,route[1:])):
  delta=np.subtract(b,a)
  n=int(np.ceil((np.linalg.norm(delta[:2])+np.deg2rad(abs(delta[2]))*radius)/step))
  for j in range(int(i>0),n+1):yield i,j,a+delta*j/n
def check(k,route,step=.25,verbose=False):
 tr,cap,bodies,leads=context(k[0],k[1:])
 par=parents(k[0],k);distmax=max(np.linalg.norm(cap.m.vertices,axis=1))
 def bound(y):
  pair=(nearest(leads[y],2. if y.startswith('C') else 1.6,cap),y)
  return pair
 out=[];t0=time.monotonic()
 for i,j,(x,z,a) in samples(route,distmax,step):
  cap.update(tr@trajectory([x,z,a]))
  ground=pts(cap.tr,cap.box0)[:,2].min()
  if ground<2:ground=pts(cap.tr,cap.m.vertices)[:,2].min()
  ignore={par} if z<2.05 else set()
  distance,b=clearance(cap,bodies,ignore,4.)
  gap,s=min(bound(key) for key in leads)
  out.append([i,j,x,z,a,distance,b,gap,s,ground])
  if (distance<.28 or gap<.28 or ground<.5 or j%40==1) and verbose:
   print(k,i,j,np.round([x,z,a,distance,gap,ground],3),b,s,flush=True)
 print(k,'steps',len(out),'seconds',round(time.monotonic()-t0,2),'min',*[np.round(np.min([z[j] for z in out]),4) for j in [5,7,9]],flush=True)
 record=dict(lid=k,local_axes=['-X_mm','+Z_mm','-Ry_deg'],pose=SHOW,knots=route,step_bound_mm=step,n=len(out),
   min_body=min(out,key=lambda r:r[5]),min_flex=min(out,key=lambda r:r[7]),min_bed=min(out,key=lambda r:r[9]),
   assumptions='After snap release. Before 2.05 mm lift the parent under the hooks is excluded. Lead radius BUS 1.60, CAM 2 mm. Flexible wire is held still. Cable estimates truncated at 1.5, rigid at 4. Bed from AABB or exact mesh. Verify physical motion, finger and tool access before use.')
 dest=D2/('lift_'+k)
 save_json(dest.with_suffix('.json'),record)
 with dest.with_suffix('.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(['section','substep','minus_x','plus_z','negative_pitch_deg','body','near_part','cable','nearest_line','bed']);w.writerows(out)
if __name__=='__main__':
 for k in sys.argv[2:]:check(k,returns if k.endswith('03') else wrist,float(sys.argv[1]),True)
