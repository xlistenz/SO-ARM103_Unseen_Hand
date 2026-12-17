"""Capsule-to-triangle check independent of the SDF used by the routed-wire solver.
The full radius includes a bound on the deviation of each original polyline from its chord.
"""
from desk import *
from scipy.spatial.transform import Rotation
from numba import njit
@njit(cache=True)
def reduction(p,tol=.028):
 # Greedily reduce original piecewise linear paths with an inflated cylinder.
 l=len(p);result=np.zeros((l,7));count=0;i=0
 while i<l-1:
  best=0.;last=i+1
  for j in range(i+2,l):
   r=p[j]-p[i];d=r@r;worst=0.
   if d<1.e-12:break
   for k in range(i+1,j):
    pk=p[k]-p[i];t=min(1.,max(0.,(pk@r)/d));q=pk-r*t
    worst=max(worst,q@q)
    if worst>tol*tol:break
   if worst>tol*tol:break
   best=np.sqrt(worst);last=j
  if np.linalg.norm(p[last]-p[i])>1.e-7:
   result[count,:3]=p[i];result[count,3:6]=p[last];result[count,6]=best
   count+=1
  i=last
 return result[:count]
def caps(p,r,tol=.028):
 row=reduction(np.ascontiguousarray(p),tol)
 start=row[:,:3];end=row[:,3:6];radius=r+row[:,6]
 c=(start+end)*.5;d=end-start;L=np.linalg.norm(d,axis=1)
 v=d/L[:,None];first=np.zeros_like(v);first[:,0]=1.
 first[abs(v[:,0])>.87]=[0.,1.,0.]
 y=np.cross(v,first);y/=np.linalg.norm(y,axis=1)[:,None]
 x=np.cross(y,v);M=np.stack([x,y,v],axis=-1)
 lo=np.minimum(start,end)-radius[:,None];hi=np.maximum(start,end)+radius[:,None]
 return c,M,L,radius,lo,hi
def caps_check(p,r,objs,cap=3.,tol=.028):
 c,m,L,rad,lo,hi=caps(p,r,tol)
 best=cap;where=[None,None]
 for label,item in objs.items():
  lower=np.maximum((lo-item.b1).max(axis=1),(item.b0-hi).max(axis=1))
  for i in np.flatnonzero(lower<best):
   if lower[i]>best:continue
   obj=fcl.CollisionObject(fcl.Capsule(rad[i],L[i]),fcl.Transform(m[i].copy(),c[i]))
   d=gap(obj,item.o)
   if d<best:
    best=d;where=[label,c[i]]
    if d<=0.:return 0.,where
 return best,where
def asranges(sp):
 return {k:2. if k[0]=='C' else 1.6 for k in sp}
def precise(s,q,bank,extra=None,cap=2.):
 s.place(q)
 bodies={str(i):t for i,t in enumerate(s.items)}
 if extra is not None:bodies.update(extra)
 sp=splines(s.arm,q,bank)
 res={}
 for k,r in asranges(sp).items():
  p=sp[k]
  d,w=caps_check(p,r,bodies,cap=cap)
  if d<.25:d,w=caps_check(p,r,bodies,cap=cap,tol=.003)
  z=p[:,2].min()-r
  res[k]=(d,w) if d<z else (z,['table',p[np.argmin(p[:,2])]])
 return res
def posekeys(arm,quick=False):
 d=text_json(D2/'routes'/('envelope_'+arm+'.json'))
 best=d['closest'];prev=set()
 def nm(q):return tuple(np.round(q,8))
 for i,q in enumerate(sequence(146,1)[:7]):
  yield 'fixed'+str(i),q
  prev.add(nm(q))
 if quick:return
 for k,r in sorted(best.items(),key=lambda x:x[1]['gap']):
  q=A(r['q'])
  if nm(q) in prev:continue
  prev.add(nm(q))
  yield k,q
 # Include waypoint and mid-phase poses from each exercise
 from trial import testset,history
 for tr in testset():
  h=history(tr,10)
  for ph in np.unique(h['stage']):
   ids=np.where(h['stage']==ph)[0]
   for i in [ids[0],ids[len(ids)//2]]:
    q=h['leader' if arm=='L' else 'q'][i]
    if nm(q) in prev:continue
    prev.add(nm(q));yield tr.name+'_'+str(i),q
def narrow(arm,quick=False):
 s=Scene(arm,wire=True)
 store=fixtures(arm);bank=read_bank(arm,'d5')
 tic=time.time();rows=[];low={}
 for i,(name,q) in enumerate(posekeys(arm,quick)):
  v=precise(s,q,bank,store)
  for k,(d,(ki,loc)) in v.items():
   if k not in low or d<low[k]['gap']:low[k]=dict(gap=d,obstacle=ki,center=loc,at=name,q=q)
  k=min(v,key=lambda k:v[k][0]);m=v[k][0]
  if i%10==0 or m<.18 or quick:print(arm,i,name,round(m,3),k,v[k][1],round(time.time()-tic,1),flush=True)
  rows.append([name,*q,*[d for d,_ in v.values()]])
 print(arm,len(rows),{k:(round(e['gap'],4),e['obstacle']) for k,e in low.items()},flush=True)
 if not quick:
  save_json(D2/'routes'/('capsules_'+arm+'.json'),dict(checks=len(rows),cap_mm=2.,minima=low))
  with (D2/'routes'/('capsules_'+arm+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
   w=csv.writer(f);w.writerow(['id']+['J'+str(i+1) for i in range(6)]+list(v));w.writerows(rows)
if __name__=='__main__':
 for a in sys.argv[1]:narrow(a,len(sys.argv)>2)
