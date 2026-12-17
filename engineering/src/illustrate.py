"""Neutral CAD visualisation and interactive display mesh preparation. Geometry in mm.
The display meshes have crease normals; never use them to regenerate manufacturing solids."""
from packet import *
from tones import *
from loftwire import cables,read_bank,uniform_sample,length
from tube import frames
from functools import lru_cache
from collections import defaultdict
import csv,time,hashlib
from dataclasses import dataclass
SCR=TMP/'viz';SCR.mkdir(exist_ok=True)
OUT=Path('04_cad')/'illustrations';OUT.mkdir(exist_ok=True)
CAPS=['BUS','BUS_S','CAM','CAM_S']
PRISM=np.array([[0.,1.,0.],[0.,0.,1.],[1.,0.,0.]])
def tube(path,r,n=21):
 p=uniform_sample(path,int(length(path)/1.18)+2)
 u,v,z,s,_=frames(p)
 phi=np.arange(n)*2*np.pi/n
 normal=np.cos(phi)[None,:,None]*u[:,None,:]+np.sin(phi)[None,:,None]*v[:,None,:]
 verts=(p[:,None,:]+r*normal).reshape(-1,3)
 ix=np.arange(len(verts)-n)
 jx=ix//n*n+(ix+1)%n
 tri=np.vstack((np.column_stack((ix,jx,jx+n)),np.column_stack((ix,jx+n,ix+n))))
 ids=np.arange(n)
 tri=np.vstack((tri,np.column_stack((ids[1:-1],ids[2:],np.zeros(n-2,dtype=int)))[...,::-1],
                len(verts)-n+np.column_stack((ids[1:-1],ids[2:],np.zeros(n-2,dtype=int)))))
 return tm.Trimesh(verts,tri,process=False)
def normed(mesh):
 v=hashlib.sha256(np.asarray(mesh.vertices).tobytes()+np.asarray(mesh.faces).tobytes()).hexdigest()[:26]
 loc=SCR/('nr_'+v+'.npz')
 if loc.is_file():
  with np.load(loc) as archive:return tuple(archive[k] for k in ('v','n','f'))
 # Split each corner only when a crease separates face normals, including re-entrant edges.
 from scipy.sparse import coo_matrix
 from scipy.sparse.csgraph import connected_components
 m=mesh.copy()
 faces=np.asarray(m.faces);n=len(faces);a=m.face_adjacency
 mask=m.face_adjacency_angles<np.deg2rad(37)
 edges=m.face_adjacency_edges[mask];a=a[mask]
 def index(t):
  f=faces[t]
  return (t[:,None]*3+np.argmax(f[:,:,None]==edges[:,None,:],axis=1)).ravel()
 both=coo_matrix((np.ones(2*len(a)),(index(a[:,0]),index(a[:,1]))),shape=(3*n,3*n))
 count,ix=connected_components(both,directed=False)
 fv=np.empty(count,dtype=np.int32);fv[ix]=faces.ravel()
 vertices=np.asarray(m.vertices)[fv].astype(np.float32)
 # Angle-weighted corner normals give equal influence to a broad planar patch and its fan.
 angles=np.asarray(m.face_angles).ravel()
 ns=np.repeat(m.face_normals,3,axis=0)
 normal=np.stack([np.bincount(ix,weights=ns[:,i]*angles,minlength=count) for i in range(3)],axis=1)
 normal/=np.maximum(np.linalg.norm(normal,axis=1)[:,None],1.e-10)
 normal=normal.astype(np.float32);faces=ix.reshape(-1,3).astype(np.uint32)
 np.savez(loc,v=vertices,n=normal,f=faces)
 return vertices,normal,faces
@lru_cache(3)
def registry(a):return installed(a) if a in ['F','L'] else read('Q')
@lru_cache(2)
def bank(a):return read_bank(a,'d5')
@lru_cache(None)
def fasteners():
 with open('02_mechanism/screws.csv',encoding='utf-8-sig') as f:return {u['id']:u for u in csv.DictReader(f)}
def assigned(k,v):
 if k in fasteners():return fasteners()[k]['through']
 if k.startswith(('F6servo','F6horn')):return 'FM6'
 if k.startswith('rail') or k.startswith('bearing'):return 'F60'
 if v['group']=='PCB':return k[0]+'02'
 return k
def special(k):
 b=fasteners().get(k)
 if b:return b['type']
 return ''
def plugmodels(a):
 # Camera datum uses the unchanged assembly pose. Plug envelopes from the overlay STEP.
 path=Path('04_cad')/'wiring'/('UH02_'+tag(a)+'_wiring.step')
 loc=SCR/('plugs_'+a+'.json')
 if not loc.is_file() or path.stat().st_mtime>loc.stat().st_mtime:
  from geom import readtree,mesh
  refs={}
  ns=fk(SHOW)
  for s,n,l,c in readtree(path,occurrence=True):
   k=n.split('/')[-1]
   if '5264' not in k:continue
   i=int(k.split('_')[1][1])-1
   m=mesh(s.moved(l)).apply_transform(inv(ns[i]))
   refs[k]=dict(v=m.vertices,f=m.faces,node=i)
  assert len(refs)==11
  save_json(loc,refs)
 out={}
 for k,v in text_json(loc).items():out[k]=dict(mesh=tm.Trimesh(v['v'],v['f'],process=False),node=v['node'],label='5264',tr=np.eye(4),group='plug')
 return out
@dataclass
class Ref:
 mesh:object
 tr:np.ndarray
 color:str
 def verts(self):return pts(self.tr,self.mesh.vertices)
 def move(self,d):return Ref(self.mesh,T(d)@self.tr,self.color)
 def place(self,m):return Ref(self.mesh,m@self.tr,self.color)
def arm(a,q=SHOW,w=40.,base=None,leads=True,showcap=True,cam=True,screws=True,plugs=True,choose=None,accent=False):
 data=registry(a).copy()
 if plugs:data.update(plugmodels(a))
 root=T(0.,0.,0.) if base is None else base
 wld=topose(data,q,w)
 out={}
 for k,v in data.items():
  if not screws and k in fasteners():continue
  if not showcap and v['label'] in CAPS:continue
  if choose and not choose(k,v):continue
  c='plug' if v['group']=='plug' else paint_id(k,v)
  if accent and k in fasteners():c='M3' if special(k)=='M3' else 'PA2'
  out[k]=Ref(v['mesh'],root@wld[k],c)
 if leads:
  for k,pl in cables(a,q,bank(a)).items():
   if k=='CAM' and not cam:continue
   out[a+'_'+k]=Ref(tube(pl,2. if k=='CAM' else 1.6),root,('cam' if k=='CAM' else 'wire' if accent else 'bus'))
 return out
def tool(q=SHOW,w=40.,**kw):
 return arm('F',q,w,base=inv(fk(q)[5]@GR0),leads=False,choose=lambda k,v:v['node']==5,**kw)
def bounds(parts):
 c=np.vstack([m.verts() for m in parts.values()]);return np.stack([c.min(0),c.max(0)])
def shape_groups(parts):
 color=defaultdict(list)
 for k,m in parts.items():color[m.color].append(m)
 for c,members in color.items():
  vs=[];ns=[];fs=[];j=0
  for m in members:
   v,n,f=normed(m.mesh)
   vs.append(pts(m.tr,v));ns.append(n@m.tr[:3,:3].T);fs.append(f+j);j+=len(v)
  yield c,np.vstack(vs),np.vstack(ns),np.vstack(fs)
if __name__=='__main__':
 for a in ['L','F']:
  p=arm(a)
  print(a,len(p),bounds(p),flush=True)
  for k,v,n,f in shape_groups(p):
   print(k,len(v),len(f),np.min(np.linalg.norm(n,axis=1)),flush=True)
 print('tool',bounds(tool()))
