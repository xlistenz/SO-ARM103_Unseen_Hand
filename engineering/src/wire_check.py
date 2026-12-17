"""Obstacle and cross-cable screening at arbitrary combined poses. No robot control.
The cable list consists only of reference geometry. Camera lead is a reserved envelope.
"""
from loftwire import *
from scipy.stats.qmc import Sobol
from scipy.spatial.distance import cdist
import itertools
def crossgaps(spans,step=2):
 # minimum centreline-to-centreline distance across separate electrical leads,
 # plus nonadjacent stretches of the long camera lead. AABB culling in world coordinates.
 r={k:(2. if k[0]=='C' else BUS) for k in spans}
 keys=list(spans);segments={};cc={}
 chain=['CG05','C12','CG13','C23','CG25','C34','CG35','C45','CG41','C56','CG52']
 for k,p in spans.items():
  seg=p if step==1 else np.vstack([p[::step],p[-1:]])
  segments[k]=(p.min(axis=0),p.max(axis=0),seg)
 for i,k in enumerate(keys):
  a,b,s=segments[k]
  for j in keys[:i]:
   if k[0]=='C' and j[0]=='C' and abs(chain.index(k)-chain.index(j))<=1:continue
   if k[0]!='C' and k[:2]==j[:2] and 'g' in (j[2],k[2]):continue
   c,d,t=segments[j]
   dist=r[k]+r[j]
   if (np.max(a-d)>dist+4. or np.max(c-b)>dist+4.):continue
   m=cdist(s,t);p,q=np.unravel_index(np.argmin(m),m.shape)
   cc['/'.join(sorted([j,k]))]=m[p,q]-dist,(s[p]+t[q])*.5
 return cc
def meshgap(h,spans,step=2,ignore_table=False):
 x=np.concatenate([p[::step] for p in spans.values()])
 d,_=h.ff.query(x,table=not ignore_table)
 out={};i=0
 for k,p in spans.items():
  r=CAM if k[0]=='C' else BUS
  n=len(p[::step]);j=i+np.argmin(d[i:i+n])
  gap=d[j]-r;point=x[j]
  out[k]=(gap,point)
  i+=n
 return out
def standing(arm,q,bank,verbose=0,step=2,threshold=.0):
 h=Harness(arm,q)
 sp=splines(arm,q,bank)
 obs=meshgap(h,sp,step)
 cross=crossgaps(sp,step)
 if verbose:
  print(arm,np.round(q,1),flush=True)
  for tag,vals in [('mesh',obs),('cable',cross)]:
   for k,(g,p) in vals.items():
    if g<threshold:print(tag,k,round(g,3),p.round(1),flush=True)
 return obs,cross
def sequence(seed=18,n=9):
 from dyn import solve_plane
 limits=A(list(LIMITS.values()))
 vals=limits[:,0]+Sobol(6,scramble=True,seed=seed).random_base2(n)*(limits[:,1]-limits[:,0])
 cal=[[0.,0.,0.,0.,2.789,40.],[0,76.03,-73.82,-2.21,2.789,38.]]
 cal+=[list(solve_plane(x,z,p)[0])+[44.] for x,z,p in [(140,20,85),(175,15,90),(190,20,80),(165,40,80),(225,40,68)]]
 assert np.all((A(cal)>=limits[:,0])&(A(cal)<=limits[:,1]))
 return np.vstack([cal,vals])
def screen(arm,name='raw',n=9):
 from rangecheck import Robot
 t=time.time()
 bank=read_bank(arm,name)
 rr=Robot(arm)
 qs=sequence(n=n)
 from collections import defaultdict
 tally=defaultdict(list)
 nt=0
 for i,q in enumerate(qs):
  if rr.table(q)[1:].min()<2:continue
  if rr.nonadj(q):continue
  nt+=1
  obs,cross=standing(arm,q,bank,int(i<3),threshold=.25)
  for dic in (obs,cross):
   for k,(gap,x) in dic.items():
    if gap<.30:tally[k].append((gap,i,x))
 print('arm',arm,nt,'t',round(time.time()-t,2),flush=True)
 for k,val in sorted(tally.items()):
  g,i,x=min(val,key=lambda p:p[0]);q=qs[i]
  print(k,len(val),'neg',sum(r[0]<0 for r in val),round(g,2),q.round(1),x.round(1))
if __name__=='__main__':screen(sys.argv[1],sys.argv[2],int(sys.argv[3]))
