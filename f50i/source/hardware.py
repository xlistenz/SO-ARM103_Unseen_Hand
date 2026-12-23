"""Clearance probes in G. External hard envelopes only.
A through shaft, brass thread and pad fit are evaluated separately, not solid cylinders through the PCB.
"""
from motion import *
from fit import moving
import gc
def cyl(x,y,lo,hi,r):
 return tm.creation.cylinder(radius=r,height=hi-lo,transform=CAM@T(x,y,(lo+hi)*.5),sections=96)
def envelope(pitch=PITCH,count=4,nut=False):
 # Circumscribed radii rounded UP (including discretisation) for columns and nuts.
 pts0=screw_centres(pitch)[:count]
 items={'spacers':combined(cyl(x,y,FACE,SEAT,2.603)for x,y in pts0),
        'front_heads':combined(cyl(x,y,SEAT+THICK,SEAT+THICK+2.,2.503)for x,y in pts0),
        'back_hardware':combined(cyl(x,y,FACE-LAND_T-(2.2 if nut else 2.),FACE-LAND_T,2.890 if nut else 2.503)for x,y in pts0)}
 return items
def module():
 return {**camera_temp(),'example_plug':rear_route()[1]}
def checks():
 mast=casing()
 arm=bodies()
 f50=arm['F50'];arm_ext={k:v for k,v in arm.items()if k!='F50'}
 p,plug=rear_route()
 obj=module()
 out=dict(note='Nominal CAD at 40 mm opening unless stated. G coordinates, millimetres. Rigid moving-part bounds also cover 2 to 84 mm. Camera back components are a conservative blanket outside clear post positions. Port and wire are examples. Fasteners are screened by circumscribed cylinders. Threads, fit and friction not simulated.',by_pitch={})
 out['extension_to_gripper']=gaps(arm_ext,mast)
 out['camera_to_gripper']=gaps(obj,arm)
 out['camera_to_extension']=gaps(obj,mast)
 print('Interfaces',out['extension_to_gripper'],out['camera_to_gripper'],out['camera_to_extension'],flush=True)
 out['axis_G']=cam_pt(0,0,YT/ss)
 out['board_centre_G']=BOARD_TO_G[:3,3]
 out['lens_end_G']=cam_pt(0,0,SHIFT+TIP_N)
 out['jaws_pinion']=moving({**mast,**obj,**envelope(29.2,4,True)},arm)
 out['lead_full_fit']=cable_screen(p,2.,{**mast,**camera_temp(),**envelope(29.2,4,True),**arm})
 out['lead_to_mount']=cable_screen(p,2.,mast)
 print('lead & tool',out['lead_full_fit'],out['lead_to_mount'],flush=True)
 save(TMP/'clearance.json',out)
 # Side transfer of the gripper motor is invariant in Y. Entire added geometry above swept box.
 out['motor_slide_min_by_Y']=min(q.bounds[0,1] for q in mast.values())-arm['F6servo13'].bounds[1,1]
 out['PA2_driver_D3p4_by_Y']=min(q.bounds[0,1] for q in mast.values())-(32.85+1.70)
 out['driver_by_hole']={}
 for pitch in [27.8,28.,28.5,29.,29.2]:
  fast=envelope(pitch,4,False)
  fast['nut_case']=envelope(pitch,4,True)['back_hardware']
  out['by_pitch'][str(pitch)]=dict(to_gripper=gaps(fast,arm),
      recess_radial_clearance=RECESS_R-2.503-abs(28.5-pitch)/math.sqrt(2),
      slot_radius_margin=SLOT_R-1.25,
      offset_from_recess_centre_mm=abs(28.50-pitch)/math.sqrt(2))
  print('pitch',pitch,out['by_pitch'][str(pitch)],flush=True)
  # Straight driver access. Rear starts directly behind screw head and extends 90 mm aft.
  rear={str(i):cyl(x,y,-93.,FACE-LAND_T-.04,2.51)for i,(x,y)in enumerate(screw_centres(pitch))}
  front={str(i):cyl(x,y,SEAT+THICK+.05,95.,2.01)for i,(x,y)in enumerate(screw_centres(pitch))}
  record=dict(rear_on_installed_arm=gaps(rear,arm),front_on_installed_arm=gaps(front,arm),
              front_on_bench=gaps(front,{'F50':f50,'barrel':obj['barrel block'],'lens':obj['lens']}),
              rear_to_frame=gaps(rear,mast))
  out['driver_by_hole'][str(pitch)]=record
  print('drivers',pitch,record,flush=True)
  save(TMP/'clearance.json',out)
 return out
def visible():

 import csv
 f=fov_test({**casing(),**envelope(29.2,4,True)})
 save(TMP/'fov.json',f)
 with (TMP/'visibility.csv').open('w',encoding='utf8',newline='')as fp:
  w=csv.DictWriter(fp,fieldnames=f[0].keys());w.writeheader();w.writerows(f)
def flex_cables():
 core=module();core.pop('example_plug')
 witness(casing(),{**core,**envelope(29.2,4,True)})
if __name__=='__main__':
 for k in sys.argv[1:]:
  {'check':checks,'visible':visible,'wire':flex_cables}[k]()
  gc.collect()
