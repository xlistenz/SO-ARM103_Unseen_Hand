from pathlib import Path
import json,sys,os,numpy as np,trimesh as tm
from scipy.spatial.transform import Rotation
D=Path(sys.argv[1]).resolve()
P=Path(__file__).resolve().parents[3]/'engineering'
sys.path.insert(0,str(P/'src'));os.chdir(P)
from frames import fk
H=P/'04_cad/kinematics'
A=np.array
out=D
data={}
for arm in 'LF':
 maps=json.loads((H/f'{arm}_map.json').read_bytes())
 read=lambda k:tm.load_mesh(str(H/k['file']),process=False).apply_scale(1000)
 q0=fk([0]*6)
 rib=tm.load_mesh(str(out/'rib.ply')).apply_transform(q0[1]@A(maps['parts'][arm+'10']['part_to_link_mm']))
 print('added stock bounds, zero yaw',rib.bounds)
 m=tm.collision.CollisionManager()
 frame=tm.collision.CollisionManager()
 close={}
 for n,v in maps['meshes'].items():
  if v['link']=='base_link':
   part=read(v).apply_transform(q0[0])
   # keep faces whose Z range overlaps within 16 mm of the bridge
   can=(part.triangles[:,:,2].max(1)>rib.bounds[0,2]-16)&(part.triangles[:,:,2].min(1)<rib.bounds[1,2]+16)
   if can.any():m.add_object(n,part.submesh([can],append=True,repair=False))
  if v['link']=='shoulder_link' and arm+'10' not in v['members']:
   p=read(v).apply_transform(q0[1])
   frame.add_object(n,p)
   close[n]=round(float(p.bounds[0,2]-rib.bounds[1,2]),3)
 G=tm.collision.CollisionManager();G.add_object('bridge',rib)
 vals=[]
 for a in np.linspace(-70,70,561):
  x=tm.transformations.rotation_matrix(np.radians(a),[0,0,1])
  G.set_transform('bridge',x)
  d,ns=G.min_distance_other(m,return_names=True)
  vals.append((float(d),float(a),ns[-1]))
 d0,near=frame.min_distance_single(rib,return_name=True)
 assert d0>0 and min(vals)[0]>0
 print(arm,'min rigid clearance',min(vals),'nonpositive',sum(v[0]<=0 for v in vals), 'other',d0,near)
 data[arm]=dict(yaw_count=len(vals),range_deg=[-70,70],step_deg=.25,minimum_mm=min(vals)[0],at_deg=min(vals)[1],nearest=min(vals)[2],collisions=sum(t[0]<=0 for t in vals))
 data[arm].update(shoulder_hardware_mm=d0,nearest_hardware=near)
(out/'motion.json').write_text(json.dumps(data,indent=2))
