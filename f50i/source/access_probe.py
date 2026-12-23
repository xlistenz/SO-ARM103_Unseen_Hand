"""Axial service clearance, including adjacent links at one neutral pose. No robot I/O.
Open-ended screwdriver shafts and optional handles. Connector cuboid is illustrative only.
"""
from hardware import *
def main():
 fk=load_fk()
 import frames
 J=frames.J
 arm=bodies(40)
 ex=casing()
 rest={}
 for name,k in mp['meshes'].items():
  if k['link']=='lower_arm_link':tr=inv(J[4]@J[5]@G)
  elif k['link']=='wrist_link':tr=inv(J[5]@G)
  else:continue
  rest[name]=imesh(name).copy().apply_transform(tr)
 print('adjacent meshes',len(rest),flush=True)
 assert len(rest)>1
 ob=makeFCL({**arm,**rest})
 frame=makeFCL(ex)
 nominal=envelope(28.,2)
 posts=makeFCL(nominal)
 def distance(test,group):
  d,q=group.min_distance_single(test,return_name=True)
  return dict(distance_mm=round(float(d),5),nearest=q)
 def col(group,mesh):
  return distance(mesh,group)
 def results(mesh):
  return {k:col(g,mesh) for k,g in [('carrier_extension',frame),('arm_neutral',ob)]}
 limits=dict(model='G, mm. Q4=0 and Q5=0, opening=40. Unpowered reference only. Gripper, adjacent wrist and forearm meshes. No fingers, cable when unplugged, or table. Camera socket and lead are examples. Handle and driver access only with harness moved clear. Tool entry axis is local N. No torque or socket force model.',travel_axis_remove_G=(-N).tolist(),plug_path={},drivers={})
 # Exact swept volume of a translated axis-aligned rectangular connector along -N.
 for d in [0.,10.,16.,25.,35.]:
  mesh=cube([-2.9,-9.91,-3.33-d],[8.60,-1.51,SEAT]).apply_transform(CAM)
  limits['plug_path'][str(d)]={**results(mesh),'fasteners':distance(mesh,posts)}
 print('USB',limits['plug_path'],flush=True)
 # A tool starting 0.30 mm behind the nominal screw head and reaching the drive
 # recess. Sweep a common, blunt-ended 16 mm diameter handle along the same line.
 for pitch in [27.8,28.,28.5,29.2]:
  row=[]
  for i,(u,v) in enumerate(screw_centres(pitch)[:2]):
   h=FACE-LAND_T
   sh=cyl(u,v,h-47.,h-1.1,2.51)
   grip=cyl(u,v,h-128.,h-47.,8.01)
   wheel=cyl(u,v,h-128.,h-47.,12.01)
   bolt=cyl(u,v,h-24.,h-.10,2.51)
   row.append(dict(column=i+1,UV=[u,v],rear_shaft_r2p51=results(sh),rear_head_entry=results(bolt),handle_r8p01=results(grip),wide_handle_r12p01=results(wheel)))
  limits['drivers'][str(pitch)]=row
 print('drivers P28',limits['drivers']['28.0'],flush=True)
 # With camera unplugged and rear screws removed. Verify the same 119 poses with
 # the neighboring wrist and lower arm included, using a single reference pose.
 obj=module();obj.pop('example_plug');nominal.pop('back_hardware')
 lift={**obj,**nominal}
 unit=makeFCL(lift)
 poses=np.vstack([np.linspace(0,2.,9)[:,None]*N,np.linspace(.5,55.,110)[:,None]*V+2.*N])
 dmin=1.e6
 for i,p in enumerate(poses):
  for k in lift:unit.set_transform(k,T(p))
  d,n=unit.min_distance_other(ob,return_names=True)
  if d<dmin:dmin,at,which=float(d),i,n
 gap=float(np.max(np.linalg.norm(np.diff(poses,axis=0),axis=1)))
 limits['board_lift']=dict(samples=len(poses),max_step=gap,minimum=dmin,at_index=at,limiting_pair=which,between_samples_lower=dmin-gap/2)
 print('removal',limits['board_lift'],flush=True)
 save(TMP/'access_probe.json',limits)
if __name__=='__main__':main()
