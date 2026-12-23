"""Millimetres in SO-ARM103 gripper frame G. X across jaws, Y up, Z to fingertips."""
import sys,os,json,math,functools
from pathlib import Path
import numpy as np
import trimesh as tm
A=np.asarray
D=Path(__file__).resolve().parent
TMP=Path(os.environ.get('CAM_TMP',str(D/'work'))).resolve()
TMP.mkdir(exist_ok=True,parents=True)
def locate_project():
 if os.environ.get('SO103_ENG'):return Path(os.environ['SO103_ENG']).resolve()
 for parent in D.parents:
  for folder in ('SO-ARM103_Unseen_Hand/engineering','engineering'):
   k=parent/folder
   if (k/'04_cad/UH02H_ParallelTool.json').is_file():return k
 return D/'SO-ARM103_Unseen_Hand/engineering'
P=locate_project()
C=P/'04_cad'
H=C/'kinematics'
def j(p):return json.loads(Path(p).read_bytes())
def save(p,r):Path(p).write_bytes((json.dumps(r,ensure_ascii=False,indent=2,default=lambda x:x.tolist())+'\n').encode())
def T(*a):
 t=np.eye(4);t[:3,3]=a[0] if len(a)==1 else a;return t
def R(n,deg):
 from scipy.spatial.transform import Rotation
 rr=np.eye(4);rr[:3,:3]=Rotation.from_euler(n,deg,degrees=True).as_matrix()
 return rr
def inv(a):return np.linalg.inv(a)
def pts(t,p):return A(p)@t[:3,:3].T+t[:3,3]
def axis(t,p):return A(p)@t[:3,:3].T
def unit(x):return A(x)/np.linalg.norm(x)
def frame(x,y,z,o):return np.vstack([np.array([x,y,z,o]).T,[0.,0.,0.,1.]])
def combined(ls):return tm.util.concatenate(list(ls))
def cube(z0,z1):
 return tm.creation.box(A(z1)-z0,T((A(z1)+z0)*.5))
def tri(fn):return tm.load_mesh(str(fn))
meta={q['id']:q for q in j(C/'validation_parts.json')} if (C/'validation_parts.json').is_file() else {}
tool={v['id']:v for v in j(C/'UH02H_ParallelTool.json')['items'].values()} if (C/'UH02H_ParallelTool.json').is_file() else {}
mp=j(H/'F_map.json') if (H/'F_map.json').is_file() else {}
G=np.array([[0.,1.,0.,0.],[1.,0.,0.,0.],[0.,0.,-1.,-61.8],[0.,0.,0.,1.]])
link=inv(G)
@functools.lru_cache(None)
def imesh(gr):
 return tri(H/mp['meshes'][gr]['file']).apply_scale(1000.)
@functools.lru_cache(None)
def part(k):
 if k in ('F6horn','F6screw'):
  g='F_pinion_link_'+('power' if k=='F6horn' else 'screw')
  return imesh(g).copy().apply_transform(A(tool[k]['placed'])@inv(A(mp['parts'][k]['part_to_link_mm'])))
 if k in meta:
  v=meta[k]
  return tri(P/v['stl']).apply_transform(A(tool[k]['placed'])@inv(A(v['design_to_stl'])))
 if k in ['F6servo13','F6servo18','FM5H']:
  gr=next(g for g,v in mp['meshes'].items() if k in v['members'])
  assert len(mp['meshes'][gr]['members'])==1
  return imesh(gr).copy().apply_transform(link)
 return imesh('F_gripper_link_'+k).copy().apply_transform(link)
def open_fingers(w=40):
 return {f'F6{n}{s}':part(f'F6{n}{s}').copy().apply_translation([(w-40)*.5*t,0,0]) for n in [2,3,4] for s,t in [('R',1),('L',-1)]}
def bodies(w=40):
 out={n:part(n)for n in ['F50','F52','F60','F65L','F65R','F6servo13','F6servo18','metal','screw','FM5H']}
 out.update(open_fingers(w))
 for k in ['F61','F6horn','F6screw']:
  out[k]=part(k).copy().apply_transform(R('z',(w-40)*.5/(2.512*18/(2*math.pi))*180/math.pi))
 return out
def load_fk():
 old=Path.cwd()
 try:
  os.chdir(P);sys.path.insert(0,str(P/'src'))
  import frames
  return frames.fk
 finally:os.chdir(old)
def makeFCL(objects):
 f=tm.collision.CollisionManager()
 for k,m in objects.items():f.add_object(k,m)
 return f
if __name__=='__main__':
 for k,m in bodies().items(): print(k,len(m.faces),m.bounds.round(3).tolist(), 'expected',tool[k]['bounds'] if k in tool and np.max(abs(A(tool[k]['bounds'])-m.bounds))>.2 else '')
 fk=load_fk()
 print('G:',fk([0]*6)[5]@G)
