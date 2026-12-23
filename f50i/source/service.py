"""Rigid removal sweep with rear screws out. Excludes plug pull, flex and handling space."""
from hardware import *
def check():
 # Move the posts with the camera, no rear screw. Remove cable first.
 base=casing()
 obj=module();obj.pop('example_plug')
 annulus=envelope(PITCH,2);annulus.pop('back_hardware')
 lift={**obj,**annulus}
 arm=bodies()
 # A 2 mm pull forward and a slide to the top of the frame.
 def sweep(scene,points):
  obstacle=makeFCL(scene)
  unit=makeFCL(lift)
  where=[];pairs=[]
  for p in points:
   for k in lift:unit.set_transform(k,T(p))
   d,n=unit.min_distance_other(obstacle,return_names=True)
   where.append(d);pairs.append(n)
  ds=np.linalg.norm(np.diff(points,axis=0),axis=1)
  i=int(np.argmin(where))
  summary=dict(start=points[0],end=points[-1],samples=len(points),minimum=where[i],between_samples_lower=float(min(where)-max(ds)/2.),pair=pairs[i],at_G_offset=points[i],largest_step_mm=max(ds))
  print('sweep',summary,flush=True);return summary
 # Separation from the plate follows from all points on extension at N<=FACE in footprint.
 pose=np.vstack([np.linspace(0,2.,9)[:,None]*N,np.linspace(.5,55.,110)[:,None]*V+2.*N])
 read=dict(travel='Disconnect and free the cable first. Remove BOTH back screws. PCB and posts travel together. First +N 2 mm then +V 55 mm, same orientation. The connector envelope is detached. No fingers or tools. Reference pitch P=28 mm.',
  vs_gripper=sweep(arm,pose))
 # Support front may rise near root, but is behind the bottom of the board at all times.
 p=pts(inv(CAM),next(iter(base.values())).vertices)
 out=p[p[:,2]>FACE+.0001]
 r0=min(float(pts(inv(CAM),m.vertices)[:,1].min()) for m in lift.values())
 read['raised_root_max_V']=float(out[:,1].max());read['stack_min_V']=r0
 read['base_check']='No raised root below the moved stack in V. Use a plane bound above all mast triangles, including crossing the root transition.'
 m=next(iter(base.values()));coord=p[m.faces]
 raised=coord[coord[:,:,2].max(axis=1)>FACE+.0001]
 read['raised_root_max_V_triangle_bound']=float(raised[:,:,1].max())
 assert read['raised_root_max_V_triangle_bound']<r0-2.
 read['mast_max_N_above_root']=float(p[:,2][p[:,1]>r0-.01].max())
 read['motor_insertion_Y_gap_with_camera']=min(float(m.bounds[0,1])for k,m in lift.items()if k!='lens')-arm['F6servo13'].bounds[1,1]
 # The lens is an exception to the Y separation bound; use YZ distance for pure X translation.
 cam=obj['lens'];motor=arm['F6servo13']
 from shapely.geometry import MultiPoint
 def yz(m):return MultiPoint(m.vertices[:,1:]).convex_hull
 read['lens_motor_YZ_hull_gap']=yz(cam).distance(yz(motor))
 read['scope']='The original F50/servo and gripper fits are inherited. Y and YZ screens cover only new geometry versus the moving motor.'
 save(TMP/'service.json',read);print('result',read,flush=True)
if __name__=='__main__':check()
