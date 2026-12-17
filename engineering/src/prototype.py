"""Engineering comparison views at a shared camera and pose for each group.
The v01 mesh cache is only a visual baseline; all release geometry is rebuilt from the STEP sources."""
from photo import *
import packet
from loftwire import splines
from intersect3 import colliding
import sys,os,itertools
PRE=Path(os.environ.get('UH_PREVIOUS',str(TMP.parent/'UHcad1215')))
DIR0=Path('04_cad')/'comparison';DIR0.mkdir(parents=True,exist_ok=True)
@lru_cache(2)
def prior(a):
 temp=packet.TMP
 packet.TMP=PRE
 try:
  d=packet.installed(a)
 finally:packet.TMP=temp
 return d
@lru_cache(2)
def proto(a,choice):
 if choice=='01':return prior(a)
 if choice=='02':return installed(a)
 old=prior(a)
 d=read(a,'T')
 for k,p in old.items():
  if p['group']!='PETG':d[k]=p
 code={'A':('A2','A'),'B':('C3','B')}[choice]
 for k in [a+'20',a+'30']+(['L51','L60'] if a=='L' else ['F62R','F62L']):
  part=k if k!='F62L' else 'F62R'
  name=part+code[int(k[1] not in '23')]
  z=np.load(TMP/'cages'/(name+'.tri.npz'))
  m=tm.Trimesh(z['V'],z['F'],process=False)
  assert m.is_volume and m.body_count==1,(k,choice)
  d[k].update(mesh=m,volume=m.volume,box=m.bounds,triangles=len(m.faces))
 return d
@lru_cache(None)
def bolts():
 with open('../v01/02_mechanism/screws.csv',encoding='utf-8-sig') as f:return {v['id']:v for v in csv.DictReader(f)}
def sub(part,choice='B',covers=True,allnodes=False,isolated=False,q=SHOW):
 from loftwire import splines
 a=part[0];idx=int(part[1])
 d=proto(a,choice);W=topose(d,q)
 orig=inv(W[part])
 idx=d[part]['node']
 def keep(k,v):
  if k==part:return True
  if not covers and v['label'] in CAPS:return False
  if allnodes:return True
  if isolated:return False
  if part in ('F62R','F62L'):return v['node']==5
  if part in ('L51','L60'):return v['node']>=5
  return v['node']==idx or k.startswith(a+'M'+str(idx))
 pp={}
 for k,v in d.items():
  if not keep(k,v):continue
  c=paint_id(k,v)
  if k in bolts():c='screw'
  if v['label'] in CAPS:c='leader' if a=='L' else ('tool' if k=='F52' else 'follower')
  pp[k]=Ref(v['mesh'],orig@W[k],c)
 if not isolated:
  import loftwire
  fn=loftwire.data_for
  if choice!='02':loftwire.data_for=lambda z:text_json(packet.cachepath(z,'T')/'manifest.json')
  try:leads=cables(a,q,bank(a));paths=splines(a,q,bank(a))
  finally:loftwire.data_for=fn
  def cross(name,lst,r=1.6):
   path=np.vstack([paths[k][:-1] for k in lst]+[paths[lst[-1]][-1:]])
   pp[name]=Ref(tube(path,r),orig,'cam' if r>1.9 else 'bus')
  if idx in [2,3]:
   bus=str(idx)+str(idx+1)
   cross('bus',[bus+'a',bus+'g',bus+'b'])
   if a=='F':cross('reserve',['C'+bus,'CG'+str(idx)+'5','C'+str(idx+1)+str(idx+2)],2.)
  elif idx in [5,6]:
   pp['bus']=Ref(tube(leads['56'],1.6),orig,'bus')
   if a=='F':cross('reserve',['C56','CG52'],2.)
 return pp
def frame(part,face):
 if part[1:] in ('20','30'):
  w=1 if part[1]=='2' else -1
  vals={'front':(.0,1.,.0),'angle':(.23,1.,-.53),'back':(-.28,-1.,.27),'caps':(.12,.24,-1)}
  x,y,z=vals[face];cy=12.5 if w==1 else -32.5
  if face=='caps':return dict(eye=(x,y*w,z*w),up=(0,w,0),origin=(10,cy,0),span=209.)
  return dict(eye=(x,y*w,z*w),up=(0,0,1.),origin=(10,cy,0),span=207.)
 if part=='L51':
  return dict(eye=(.12 if face=='angle' else 0,-1.,.13 if face=='angle' else .0),up=(0,0,-1),origin=(-21.,0.,45.),span=164.)
 if part=='L60':
  return dict(eye=(.23 if face=='angle' else .0,-.17 if face=='angle' else .0,1.),up=(0,1,0),origin=(-10.,-20.,-5.),span=113.)
 if part in ('F62R','F62L'):return dict(eye=(.32 if face=='angle' else .0,.44 if face=='angle' else .0,-1.),up=(0.,1.,0.),origin=(-2,27.,20.),span=164.)
 raise ValueError(part)
def compare_one(part,choice,face,covers=True,width=900,spp=15):
 pp=sub(part,choice,covers)
 args=frame(part,face)
 fn=DIR0/(part+'_'+choice+'_'+face+('' if covers else '_open')+'.png')
 ray(pp,fn,**args,size=(width,int(width*.764)//2*2),spp=spp,energy=.94)
 return fn
if __name__=='__main__':
 for arg in sys.argv[1:]:
  part,variant,face,covers,w,n=arg.split(':')
  for k in part.split(','):
   for fz in face.split(','):
    for c in variant.split(','):
     compare_one(k,c,fz,covers!='0',int(w),int(n))
