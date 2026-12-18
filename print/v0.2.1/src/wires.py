from pathlib import Path
import json,sys,os,numpy as np,trimesh as tm
D=Path(sys.argv[1]).resolve()
P=Path(__file__).resolve().parents[3]/'engineering'
sys.path.insert(0,str(P/'src'));os.chdir(P)
from frames import fk,pts,inv
H=P/'04_cad/kinematics';out={}
for arm in 'LF':
 maps=json.loads((H/f'{arm}_map.json').read_bytes())
 q0=fk([0]*6)
 rib=tm.load_mesh(str(D/'rib.ply')).apply_transform(q0[1]@np.array(maps['parts'][arm+'10']['part_to_link_mm']))
 mi,ma=rib.bounds.copy();mi-=.1;ma+=.1
 spans={}
 for key in ['01a','01b','12a','12b','23a']+(['C12','C12s','C23'] if arm=='F' else []):
  arr=np.load(P/f'02_mechanism/routes/bank/{arm}_{key}_d5.npz')
  spans[key]=(arr['a'],arr['p'])
 def gap(x):
  ds=np.linalg.norm(np.maximum(0,np.maximum(mi-x,x-ma)),axis=-1)
  seg=np.max(np.linalg.norm(np.diff(x,axis=-2),axis=-1))
  return float(ds.min()-.5*seg)
 q=spans['12b'][0]
 # Map all points back into the zero-yaw frame. Include the straight runs in the covers.
 tr=np.stack([(q0[1]@inv(fk([a,0,0,0,0,0])[1])@q0[0]) for a in q])
 def turn(x):return x@tr[:,:3,:3].transpose(0,2,1)+tr[:,None,:3,3]
 def joins(u,v):return np.linspace(u,v,61,axis=-2)
 wires={k:turn(spans[k][1]) for k in ['01a','01b','12a','12b']}
 for k in ['01','12']:wires[k+'g']=joins(wires[k+'a'][:,-1],wires[k+'b'][:,0])
 wires['23a']=pts(q0[1],spans['23a'][1])
 if arm=='F':
  wires['C23']=pts(q0[1],spans['C23'][1])
  u,v=turn(spans['C12'][1]),turn(spans['C12s'][1])
  for a in [0,20,40,60,78,82,90]:
   p=u+(v-u)*(1-np.cos(np.deg2rad(a)))
   wires['C12_'+str(a)]=p
   k=int(np.argmin(abs(spans['C23'][0]-min(a,78))))
   wires['CG13_'+str(a)]=joins(p[:,-1],np.broadcast_to(wires['C23'][k,0],(len(q),3)))
 out[arm]={k:round(gap(w)-(2.0 if k.startswith('C') else 1.6),3) for k,w in wires.items()}
 print(arm,out[arm],flush=True)
 assert min(out[arm].values())>0
(D/'cable.json').write_text(json.dumps(out,indent=2))
