"""Portable engineering explorer and reproducible surface fields as 3D triangle data.
Finite element results are sampled on exterior faces of tetrahedra without re-solving.
Each displayed stress belongs to the parent volume cell, not to a recovered node.
"""
from stress import fields,recover,strengths,safety_ratio,DIR
from frames import TMP
from studio import text_json,save_json
from pathlib import Path
import base64,zlib,numpy as np,sys,io,json,gc
A=Path('03_analysis')
DST=TMP/'explorer'
DST.mkdir(exist_ok=True)
BASE=Path('src')
def encode(x):
 if isinstance(x,np.ndarray):return x.tolist()
 if isinstance(x,np.number):return x.item()
 if isinstance(x,np.bool_):return bool(x)
 raise TypeError(type(x))
def b64(raw):return base64.b64encode(raw).decode('ascii')
def cast(vec,tp):return b64(np.ascontiguousarray(vec,dtype=tp).tobytes())
def surface(x,t):
 # Extract unique faces with normals pointing outwards. No smoothing of face fields.
 ix=t[:,[[1,2,3,0],[2,0,3,1],[0,1,3,2],[0,2,1,3]]].reshape(-1,4)
 key=np.sort(ix[:,:3].astype(np.int64),axis=1)
 n=len(x)
 ident=(key[:,2]*n+key[:,1])*n+key[:,0]
 _,ii,cnt=np.unique(ident,return_index=True,return_counts=True)
 assert np.max(cnt)==2
 ii=ii[cnt==1]
 f=ix[ii,:3].copy()
 yy=x[f]
 norm=np.cross(yy[:,1]-yy[:,0],yy[:,2]-yy[:,0])
 back=np.sum((x[ix[ii,3]]-yy[:,0])*norm,axis=1)>0.
 f[back]=f[back][:,::-1]
 ids,ff=np.unique(f.ravel(),return_inverse=True)
 assert len(ids)<65535
 return ids,ff.reshape(-1,3),ii//4
def one(name,log,index,tag):
 x,t,V,Q,u,rho,m=fields(name,1.15,tag)
 ids,f,cell=surface(x,t)
 y=x[ids]
 assert np.max(abs(y))<180
 cases={}
 bf=A/'stability'/(name+'_1.15.json')
 buck=text_json(bf) if bf.is_file() else {}
 def displacement(d):
  size=np.max(abs(d))
  return dict(scale=size/32760.,data=cast(np.rint(d/(size/32760.)),'<i2'))
 for k,case in log['cases'].items():
  entry=case['links'][index]
  d=u@np.asarray(entry['load'])
  ratio=safety_ratio(strengths(recover(x,t,d)))
  screen=entry.get('screen',{})
  if screen:assert abs(1./np.max(ratio)-screen['rawFactor'])<.00002
  # transfer function sqrt(utilisation/2.25), held over each triangle
  q=np.rint(np.clip(np.sqrt(ratio[cell]/2.25)*255.,0.,255.))
  cases[k]=dict(delta=displacement(d[ids]),stress=cast(q,'u1'),peak=float(ratio.max()),peakDisp=float(np.max(np.linalg.norm(d,axis=1))),link=entry)
  if k in buck:
   rec=buck[k]
   mode=np.load(DIR/(name+'_1.15_'+k+'_mode.npz'))['mode'][ids]
   cases[k].update(buckling=rec['factor'],shape=displacement(mode))
 data=dict(name=name,cases=cases,xyz=cast(np.rint(y*160),'<i2'),tri=cast(f,'<u2'),rho=cast(np.rint(np.clip(rho[cell],0.,1.)*255),'u1'),
           nodes=len(x),elements=len(t),outer=len(f),ne=len(ids),origin=(x.max(0)+x.min(0))*.5)
 print('body',name,len(x),len(t),len(ids),len(f),flush=True)
 return data
def results():
 store={}
 for a in 'FL':
  full=text_json(A/('link_response_'+a+'.json'))
  for typ in ('sliced','reference'):
   s=full[typ]['1.15']
   for i,name in enumerate(s['parts']):
    data=one(name,s,i,'_print' if typ=='sliced' else '')
    store[name]=data
    gc.collect()
 return store
def simp():
 from volume_report import cases
 return cases()
def build():
 log={a:text_json(A/('link_response_'+a+'.json')) for a in 'FL'}
 raw=dict(arms=log,simp=simp(),fields=results(),
   reach=np.genfromtxt(A/'reach/tip_xz.csv',delimiter=',',skip_header=1),bounds=text_json(A/'reach/extrema.json'))
 blob=json.dumps(raw,default=encode,allow_nan=False,separators=(',',':')).encode('utf-8')
 compact=zlib.compress(blob,8)
 (DST/'data.bin').write_bytes(compact)
 print(len(blob),len(compact),flush=True)
def write():
 s=(BASE/'engineering.html').read_text(encoding='utf8')
 extra=A/'simp/continuation/convergence.json'
 s=s.replace('@@EXTRA@@',extra.read_text(encoding='utf8') if extra.exists() else '{}')
 s=s.replace('@@BLOB@@',b64((DST/'data.bin').read_bytes())).replace('@@THREE@@',b64((BASE/'vendor/three.module.min.js').read_bytes()))
 s=s.replace('@@LICENSE@@',(BASE/'vendor/THREE-LICENSE.txt').read_text(encoding='utf8')).replace('@@JS@@',(BASE/'engineering.js').read_text(encoding='utf8'))
 assert '@@' not in s
 Path('Engineering.html').write_text(s,encoding='utf8')
 print('Explorer',len(s),flush=True)
if __name__=='__main__':
 if '--page' not in sys.argv:build()
 if '--fields' not in sys.argv:write()
