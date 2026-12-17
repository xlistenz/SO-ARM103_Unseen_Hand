"""Shared assembly registry. All shapes local to the part's reference planes, paths in millimetres.
This module only reads design files. It cannot send instructions to a printer or a robot.
"""
from geom import *
from frames import *
from gripper import *
from functools import lru_cache
from dataclasses import dataclass
from typing import Any
G=9.80665
PRINTED={'base':'00','basecap':'01','board':'02','shoulder':'10','j2cap':'11','upper':'20','fore':'30','j4cap':'31','wrist':'40','roll':'50','handle':'51','trigger':'60','froll':'50A','fjaw':'60A'}
REFPC=list(PRINTED)[:9]
D2=Path('02_mechanism');D3=Path('03_analysis');D4=Path('04_cad');D5=Path('05_bambu')
for _p in (D2,D3,D4,D5):_p.mkdir(exist_ok=True)
# G -> motor STL coordinates. X motor is opposite G.y, Y motor is G.x.
def project_tip(w=40):return G0@T(0,0,FRAME_TIP)
TIP=project_tip()[:3,3]
def motor6link():return G0@inv(G2M)
@lru_cache(None)
def stock(k):return solid(body(101,pinfo(k)[1]))
@lru_cache(None)
def motor_mesh(idler=True):
 n="sts3215_03a_"+('' if idler else 'no_horn_')+"v1.stl"
 return tm.load(D/'101'/n).apply_scale(1000)
@dataclass
class Part:
 id:str
 label:str
 node:int
 transform:np.ndarray
 shape:Any
 group:str='PETG'
 def world(self,nodes):return nodes[self.node]@self.transform
 def pose(self,nodes):return go(self.shape,self.world(nodes))
 def mesh(self):
  if hasattr(self,'_tri'):return self._tri
  self._tri=self.shape.copy() if isinstance(self.shape,tm.Trimesh) else mesh(self.shape,*( (.016,.12) if self.id in ('F40','L40') else () ))
  return self._tri
 def com(self):
  return pts(self.transform,self.shape.center_mass if isinstance(self.shape,tm.Trimesh) else A(self.shape.Center().toTuple()))
 def withshape(self,s):
  return Part(self.id,self.label,self.node,self.transform,s,self.group)
def assembly(arm='F',version='raw',w=40,hw=True):
 assert arm in ('L','F')
 out={}
 leader=arm=='L'
 def add(*a):
  k=Part(*a);assert k.id not in out,k.id;out[k.id]=k
 def p(k):
  i,n,m=pinfo(k)
  add(arm+PRINTED[k],k,i,m,stock(k))
 for k in REFPC:p(k)
 if leader:
  for k in ['roll','handle','trigger']:p(k)
 elif version=='A':
  for k in ['froll','fjaw']:p(k)
 else:
  for k,(s,tfm) in gparts(w).items():add(k,k[:3],5,G0@tfm,s)
 if hw:
  for i in range(1,7 if leader or version=='A' else 6):
   add(arm+'M'+str(i),'M'+str(i),i-1,VM[i],motor_mesh(i!=5 and (i!=6 or not leader)),'motor')
  if not leader and version!='A':
   for k,s in hardware(w).items():
    if k in ['F5screw','F5horn']:continue
    add(k,k,5,G0,s,'steel' if 'bolt' in k or 'screw' in k else 'kit')
 if version not in ('raw','A'):
  from adaptations import alter
  alter(out,arm,version,w)
 return out
# No roll singularity because θ is applied directly at J5 with equal and fixed orthogonal axes
def straight():
 return np.array([0.,np.degrees(np.arctan2(112.57,28.)),0.,0.,2.789,0.])+A([0.,0.,np.degrees(np.arctan2(5.2,134.9)-np.arctan2(112.57,28.)),-np.degrees(np.arctan2(5.2,134.9)),0.,0.])
def dumpjs(path,data):
 def encoder(o):
  if isinstance(o,np.ndarray):return o.tolist()
  if isinstance(o,np.generic):return o.item()
  if isinstance(o,Path):return str(o)
  raise TypeError(str(o))
 Path(path).write_text(json.dumps(data,ensure_ascii=False,indent=2,default=encoder,allow_nan=False),encoding='utf-8')
def readjs(path):return json.loads(Path(path).read_text(encoding='utf8'))
