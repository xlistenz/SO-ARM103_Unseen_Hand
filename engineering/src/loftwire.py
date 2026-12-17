"""Generate families of continuous fixed-arclength spans by rotating one joint in small steps.
All channels stay open at both ends. A maximum 8.5 mm redistributes through F13 along
the single camera lead. The different electrical links are never spliced together.
"""
from harness import *
import csv
from scipy.spatial.transform import Rotation
OUT=TMP/'cables';OUT.mkdir(exist_ok=True)
REPORT=Path('02_mechanism')
LIMITS={**JOINTS,6:(3.,84.)}
PARENT={'01a':0,'01b':0,'12a':0,'12b':0,'23a':1,'23b':2,'34a':2,'34b':3,'45a':3,'45b':3,'56a':3,'56b':4,'C12':0,'C23':1,'C34':2,'C45':3,'C56':4}
PASS={'01a':('03',1),'12a':('04',1),'23a':('23',-1),'34a':('33',-1),'45a':('42',1),'56a':('43',1)}
TO_ID={'12b':1,'23a':2,'34a':3,'45a':4,'45b':4,'56a':4,'56b':5,'C12':1,'C23':2,'C34':3,'C45':4,'C56':5}
def folder(arm,key,name='raw'):
 f=arm+'_'+key+'_'+name+'.npz'
 if os.environ.get('UH_FLEX_REV')=='2' and name=='d5' and key in ('12b','45a'):
  return TMP/'cablesH'/f
 return OUT/f
def seq(k,step):
 if k==0:return np.array([0.])
 a,b=LIMITS[k]
 mid=2.789 if k==5 else 0.
 return np.unique(np.r_[np.arange(a,b+.01,step),a,b,mid,0.])
def blend_previous(cx,q0,key,h,cur):
 n=cur.n;j=TO_ID.get(key,0)
 if not j:return cx
 if key[0:2]=='45' and key[-1]=='b' or key=='56a':d=np.ones((n-1,1))
 else:d=np.arange(1,n)[:,None]/n
 m=h.n[j]@inv(fk(q0)[j])
 x=cx.copy();p=x[:-2].reshape(-1,3)
 p+=d*(pts(m,p)-p)
 return x
def selfclash(p,r):
 d=float(length(p));w=uniform_sample(p,int(2*d)+2)
 pairs=cKDTree(w).query_pairs(2*r+.50,output_type='ndarray')
 far=pairs[np.diff(pairs,axis=1).ravel()>18]
 return len(far)>0
def deform(h,key,first=None,verbose=False,fix=True):
 cur,L=pathspec(h,key)
 ref=None;initial=None
 if first is not None:
  initial=blend_previous(first[1],first[0],key,h,cur)
  ref=(cur.t@cur.points(initial),.008)
 def run(L,factor,cap,start,focus=ref):
  x,v,p=cur.optimize(h.ff,L,warm=start,clear=.60,maxiter=cap,favor=focus,factor=factor)
  v['self']=selfclash(p,cur.r)
  v['err']=abs(v['L']-target)
  return x,v,p
 target=L
 if not fix:L=None
 res=run(L,.82,145 if ref is not None else 415,initial)
 def quality(opt):
  v=opt[1]
  jump=0 if ref is None else vec(cur.t@cur.points(opt[0])-ref[0]).max()
  return 500*v['self'] + 25*max(0.,.49-v['clear'])**2 + 20*max(0.,cur.R-v['R'])**2 + 5*max(0.,v['err']-.08)**2 + .05*jump
 if quality(res)>.55:
  other=run(L,2.55,250,res[0])
  if quality(other)<quality(res):res=other
 if quality(res)>1.6 and fix:
  u=run(None,.7,260,None,None)
  other=run(L,1.25,370,u[0])
  if quality(other)<quality(res):res=other
 x,v,p=res;v['target']=target
 # Resample uniformly for interpolation between poses.
 points=uniform_sample(p,181)
 if verbose:print(key,v['L'],v['R'],v['clear'],v['self'],flush=True)
 return x,v,points
def solve_set(arm,name='raw',step=5.,keys=None):
 start=time.time()
 for key in keys if keys is not None else FLEX:
  if arm=='L' and key[0]=='C':continue
  source='C12' if key=='C12s' else key
  j=FLEX[source];angles=seq(j,step)
  if source=='C12' and key!='C12s' and keys is None:
   solve_set(arm,name,step,['C12s'])
  middle=0.0 if j!=5 else 2.789;skel=None
  results={};begin=time.time()
  for side in [1,-1]:
   prev=skel
   track=angles[angles>=middle] if side==1 else angles[angles<middle][::-1]
   for a in track:
    q=ZERO.copy()
    if j:q[j-1]=a
    if key=='C12s':q[1]=90.
    h=Harness(arm,q)
    x,v,points=deform(h,source,prev)
    v.update(a=a)
    if a==middle:skel=(q,x)
    prev=q,x
    r=pts(inv(h.n[PARENT[source]]),points)
    results[a]=v,r,x
  va=[results[a][0] for a in angles]
  rr=np.stack([results[a][1] for a in angles]);xx=np.stack([results[a][2] for a in angles])
  S=np.column_stack([[v[k] for v in va] for k in ['a','L','target','err','R','clear','self','E','n']])
  jump=vec(np.diff(rr,axis=0)).max(axis=1,initial=0)
  print(arm,key,len(va),'err R gap self',np.round([S[:,3].max(),S[:,4].min(),S[:,5].min(),S[:,6].max()],3),
        'jump',round(jump.max(initial=0.),1),'t',round(time.time()-begin,1),flush=True)
  np.savez_compressed(folder(arm,key,name),a=angles,p=rr,score=S,X=xx)
 print(arm,'total sec',round(time.time()-start,1),flush=True)
def sub(a,b,t):return a+t*(b-a)
def upsample(t,arr,x):
 if len(t)==1:return arr[0]
 k=max(1,min(len(t)-1,int(np.searchsorted(t,x))))
 a,b=t[k-1:k+1]
 return sub(arr[k-1],arr[k],(x-a)/(b-a))
def read_bank(arm,name='raw'):
 outs={}
 for key in list(FLEX)+['C12s']:
  if key[0]=='C' and arm=='L':continue
  t=np.load(folder(arm,key,name));outs[key]=(t['a'],t['p'],t['score'])
 return outs
def splines(arm,q,bank,straight_runs=True,points=None):
 ns=fk(q)
 out={}
 for key,(t,arr,score) in bank.items():
  if key=='C12s':continue
  j=FLEX[key]
  p=upsample(t,arr,q[j-1])
  if key=='C12':
   t2,arr2=bank['C12s'][:2]
   p=sub(p,upsample(t2,arr2,q[0]),1.-np.cos(np.deg2rad(q[1])))
  out[key]=pts(ns[PARENT[key]],p)
 if straight_runs:
  sets={k+'g':(k+'a',k+'b') for k in ['01','12','23','34','45','56']}
  if arm=='F':
   sets.update({'CG13':('C12','C23'),'CG25':('C23','C34'),'CG35':('C34','C45'),'CG41':('C45','C56')})
  for k,(a,b) in sets.items():
   u,v=out[a][-1],out[b][0]
   out[k]=np.linspace(u,v,max(4,int(vec(v-u)/.75)+1))
  if arm=='F':
   ts=data_for(arm)
   for k in ('05','52'):
    d=ts[arm+k];c,a,b=pose_guide(ns[d['node']]@A(d['tr']))
    st,en=(-16.62,16.62)
    if k=='05':st-=32.
    if k=='52':en+=15.
    out['CG'+k]=np.linspace(c+st*a,c+en*a,1+int((en-st)/.75))
 if points:out={k:uniform_sample(p,points) for k,p in out.items()}
 return out
def cables(arm,q,bank):
 spans=splines(arm,q,bank)
 lo={k:np.vstack([spans[k+'a'][:-1],spans[k+'g'][:-1],spans[k+'b']]) for k in ['01','12','23','34','45','56']}
 if arm=='F':
  lo['56']=np.vstack([lo['56'],pts(fk(q)[5]@GR0,[4.95,14.,-45.0])])
  lo['CAM']=np.vstack([spans[k][:-1] for k in ['CG05','C12','CG13','C23','CG25','C34','CG35','C45','CG41','C56','CG52']]+[spans['CG52'][-1:]])
 return lo
if __name__=='__main__':
 solve_set(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else 'raw',float(sys.argv[3]) if len(sys.argv)>3 else 5.,sys.argv[4:] or None)
