"""Installed robot link sweeps. All fasteners and the XIAO reference are present.
The only designed contacts across moving bodies are the hub of the parent motor
with its own driven horn, rear horn and central retaining screw. All other plastic,
fasteners and case interfaces between consecutive links are checked.
"""
from rangecheck import *
from loftwire import LIMITS
from studio import save_json
import gc
D2=Path('02_mechanism')
D3=Path('03_analysis')
limits=A(list(LIMITS.values()))
def adjacent_groups(d,m,a,j):
 parent=[k for k,v in d.items() if v['node']==j-1]
 child=[k for k,v in d.items() if v['node']==j]
 case=a+'M'+str(j)
 assert case in parent
 contact={case+'H',case+'I',a+'J%dZ'%j}
 return [([k for k in parent if k!=case],child),
         ([case],[k for k in child if k not in contact])]
class Axis:
 def __init__(self,d,a,j,width):
  m=linkmeshes({k:v for k,v in d.items() if v['node'] in [j-1,j]},width)
  self.j=j;self.width=width;self.tiers=[]
  self.per={}
  for u,v in adjacent_groups(d,m,a,j):
   if u and v:self.tiers.append((Item(compound(m[k] for k in u)),Item(compound(m[k] for k in v)),u,v))
  self.parts=m
 def evaluate(self,q,measure=True,details=False):
  tr=J[self.j]@R('z',q)
  ds=[]
  for p,c,i,j in self.tiers:
   c.update(tr)
   if p.contact(c):x=0.
   else:x=p.distance(c) if measure else 1000.
   ds.append(max(0.,x))
  if not details:return ds
  pairs=[]
  def item(k):
   if k not in self.per:self.per[k]=Item(self.parts[k])
   return self.per[k]
  for di,(_,_,u,v) in zip(ds,self.tiers):
   if di>min(ds)+.12:continue
   for i in u:
    p=item(i)
    for j in v:
     c=item(j);c.update(tr)
     if p.lower(c)>di+.10:continue
     d=p.distance(c)
     if d<di+.02:pairs.append([i,j,round(max(0.,d),4)])
  return ds,pairs
def sweep(arm,step=.5,tag=''):
 data=installed(arm);t=time.time()
 all_results={};samples=[]
 for j in range(1,7 if arm=='L' else 6):
  widths=[0,42,84] if arm=='F' and j==5 else [42]
  for w in widths:
   fixed=Axis(data,arm,j,w)
   a,b=LIMIT[j-1]
   lo,hi=limits[j-1]
   ag=np.unique(np.r_[a,b,np.arange(np.ceil(a/step),np.floor(b/step)+.01)*step,lo,hi])
   d=np.array([fixed.evaluate(q) for q in ag])
   for q,ds in zip(ag,d):samples.append([arm,j,w,q,lo<=q<=hi,*ds])
   gap=d.min(axis=1);test=(ag>=lo)&(ag<=hi)
   invalid=intervals(ag[gap==0],step)
   inside=intervals(ag[test&(gap==0)],step)
   pq=[np.argmin(np.where(test,x,np.inf)) for x in [gap,*d.T]]
   critical=[]
   for k in np.unique(pq):
    ds,pairs=fixed.evaluate(ag[k],details=True)
    critical.append(dict(q=ag[k],clearance=ds,pairs=pairs[:6]))
   key=str(j)+'_'+str(w)
   entry=dict(range=[lo,hi],collisionsDeg=invalid,failedInsideDeg=inside,
       sample_count=len(ag),checkedInside=int(test.sum()),minimum=gap[test].min(),minimumByGroup=d[test].min(axis=0),
       above_035mm=intervals(ag[gap>.35],step),closest=critical)
   print(arm,key,round(time.time()-t,2),invalid,inside,entry['minimumByGroup'].round(3),critical[0]['pairs'][:2],flush=True)
   all_results[key]=entry
   del fixed;gc.collect()
 file='axis_'+arm+tag
 save_json(D2/(file+'.json'),all_results)
 with (D2/(file+'.csv')).open('w',newline='') as f:
  wr=csv.writer(f)
  wr.writerow(['arm','joint','width_F_mm','angle_deg','in_route','parent_except_case_mm','case_except_hub_mm']);wr.writerows(samples)
 return all_results
if __name__=='__main__':
 for a in sys.argv[1]:sweep(a,float(sys.argv[2]) if len(sys.argv)>2 else .5,sys.argv[3] if len(sys.argv)>3 else '')
