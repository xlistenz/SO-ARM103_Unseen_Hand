"""Independent kinematic reader vs. CAD frame math, all nominal time samples, and per-part checks."""
from urdf_model import *
from packet import topose
import csv
from functools import lru_cache
import yourdfpy
def gen_paths():
 q=Path('03_analysis/reach')
 dataset=list(text_json(q/'trial_torque.json'))
 for id in dataset+['flat_160']:
  p=(q if id!='flat_160' else q.parent/'flat')/(id+'.csv')
  with p.open(encoding='utf-8-sig') as fd:
   vals=[[float(r[k]) for k in ['J1','J2','J3','J4','J5','F_opening_mm','X','Y','Z',*[f'leader_J{i}' for i in range(1,6)],'L6']] for r in csv.DictReader(fd)]
   yield id,A(vals)
def cfg(arm,q,width):
 return np.r_[np.deg2rad(q[:5]),np.deg2rad(q[5]) if arm=='L' else (width-40.)/(2.*HALF)]
def load(a):
 mapping=text_json(out/(a+'_map.json'))
 model=yourdfpy.URDF.load(str(out/mapping['urdf']),build_scene_graph=True,load_meshes=True)
 assert model.validate() and model.actuated_joint_names==JN
 assert model.base_link=='table_origin'
 assert len(model.scene.geometry)==len(mapping['meshes'])
 counts=0;diff=0.
 for k,d in mapping['meshes'].items():
  mesh=model.scene.geometry[k]
  diff=max(diff,float(abs(mesh.bounds-d['bounds_m']).max()))
  assert len(mesh.faces)==d['faces']
  counts+=len(mesh.faces)
 assert diff<1.e-8
 known=installed(a);emax=0.;ang=0.
 for width,j6 in [(2.,3.),(40.,40.),(82.,84.)]:
  q=np.r_[27.,-28.,13.,38.,2.789,j6]
  model.update_cfg(cfg(a,q,width))
  frames={k:model.get_transform(k) for k in model.link_map}
  exact=topose(known,q,width)
  for k,p in mapping['parts'].items():
   true=to_SI(exact[k]);actual=frames[p['link']]@to_SI(A(p['part_to_link_mm']))
   emax=max(emax,np.linalg.norm(true[:3,3]-actual[:3,3])*1000.)
   ang=max(ang,float(abs(true[:3,:3]-actual[:3,:3]).max()))
 assert emax<1e-6 and ang<1e-8
 return model,dict(urdf=mapping['urdf'],parts=len(known),visual_files=len(mapping['meshes']),faces=counts,mesh_max_bound_error_m=diff,part_positions_mm=emax,part_rotation_matrix_error=ang,part_check_poses=3)
def main():
 arms={};totals={}
 for a in 'FL':arms[a],totals[a]=load(a);print(a,totals[a],flush=True)
 cases={}
 FF=arms['F'];LL=arms['L']
 for key,seq in gen_paths():
  maximum=np.zeros(5);scene_max=0.;nearby=0
  for row in seq:
   f=cfg('F',row[:5],row[5]);l=cfg('L',row[9:],row[5])
   FF.update_cfg(f);LL.update_cfg(l)
   pt=FF.get_transform('tcp')[:3,3]*1000
   l0=FF.get_transform('finger_l')[:3,3]*1000
   r0=FF.get_transform('finger_r')[:3,3]*1000
   trig=LL.get_transform('trigger_link')
   ref=to_SI(fk(row[9:])[-1])
   # The trimesh scene graph skips changes below 1e-8 metres. Retain the actual streamed
   # deviation, then independently recompute those poses starting at a distant width.
   streamed=abs(np.linalg.norm(l0-r0)-row[5])
   scene_max=max(scene_max,float(streamed))
   if streamed>1.e-6:
    assert streamed<2.01e-5
    nearby+=1
    FF.update_cfg({'gripper':0.});FF.update_cfg(f)
    l0=FF.get_transform('finger_l')[:3,3]*1000
    r0=FF.get_transform('finger_r')[:3,3]*1000
   err=[np.linalg.norm(pt-row[6:9]),abs(np.linalg.norm(l0-r0)-row[5]),np.linalg.norm(pt-(l0+r0)*.5),
        np.linalg.norm(trig[:3,3]-ref[:3,3])*1000,np.abs(trig[:3,:3]-ref[:3,:3]).max()]
   maximum=np.maximum(maximum,err)
  cases[key]=dict(frames=len(seq),max_streamed_width_mm=scene_max,refreshes=nearby,tip_vs_trace_mm=maximum[0],width_mm=maximum[1],jaw_center_mm=maximum[2],
    trigger_origin_mm=maximum[3],trigger_rotation_matrix=maximum[4])
  print(key,len(seq),maximum,flush=True)
  assert maximum[0]<.00012 and max(maximum[1:])<1.e-6
 result=dict(reader='yourdfpy '+yourdfpy.__version__,models=totals,cases=cases,total_pose_pairs=sum(v['frames'] for v in cases.values()),
    interpretation='Kinematic replay of ten 100-Hz traces (both arms). Streamed scene graph retains translations below 1e-8 m. For changes under this threshold we also re-evaluate from a different pose and report both errors. Wires and contact constraints omitted. Kinematic agreement does not imply dynamic feasibility or a hardware calibration.')
 save_json(out/'verification.json',result)
 print(result['reader'],result['total_pose_pairs'],flush=True)
if __name__=='__main__':main()
