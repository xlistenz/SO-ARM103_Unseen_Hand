"""Pose qualification for the installed arm, passive trajectory only.
Swept jaws are conservatively convexified over the entire width interval for
table and non-neighbour tests. Keep adjacent axis pairs in a separate check.
"""
from envelope import *
from wire_check import standing,sequence,splines,cables,read_bank,Harness,meshgap,crossgaps,vec,length,BUS,CAM
from dyn import solve_plane
import csv,json,time
BANK='d5'
def template(a):
 d=installed(a)
 # Do not let the intended exit from the PCB plug count as an obstruction.
 # The plug is retained for the rigid clearance test.
 p=linkmeshes(d,40.)
 if a=='F':
  for k in list(p):
   if k[:3] in ('F62','F63','F64'):
    verts=p[k].vertices
    p[k]=tm.convex.convex_hull(np.r_[pts(change_width(k,0),verts),pts(change_width(k,84),verts)])
   elif k=='F61':
    p[k]=tm.creation.cylinder(radius=8.83,height=9.96,sections=64).apply_transform(GR0@T(0,0,-4.2+3.02))
 return d,p
class Scene:
 def __init__(self,a,wire=False):
  self.arm=a;self.items=[];self.hull=[]
  d,p=template(a)
  self.labels=[]
  for j in range(7 if a=='L' else 6):
   labels=[k for k,v in d.items() if v['node']==j and not(wire and k==a+'PCB_socket3')]
   self.labels.append(labels)
   b=compound(p[k] for k in labels)
   self.items.append(Item(b));self.hull.append(shape_hull(b))
 def place(self,q,X=None):
  ns=fk(q)
  if X is not None:ns=[X@h for h in ns]
  for x,t in zip(self.items,ns):x.update(t)
  return ns
 def table(self):
  return np.array([(v@x.tr[2,:3]).min()+x.tr[2,3] for v,x in zip(self.hull,self.items)])
 def rad(self):
  return max(np.linalg.norm(pts(x.tr,v)[:,:2],axis=1).max() for v,x in zip(self.hull,self.items))
 def pair(self,other=None,cull=3.):
  # Distances over cull are reported as a lower bound, never as exact minima.
  best=cull;pair=None
  for j,p in enumerate(self.items):
   for i,t in enumerate(other.items if other is not None else self.items[:max(0,j-1)]):
    if p.lower(t)>best:continue
    if p.contact(t):return 0.,(i,j)
    d=p.distance(t)
    if d<best:best=d;pair=(i,j)
  return best,pair
 def test(self,q,table_min=4.,other_min=2.,cull=4.):
  self.place(q)
  h=self.table()
  if h[1:].min()<table_min:return 'table',h[1:].min(),None
  g,pair=self.pair(cull=cull)
  if g<=0.:return 'cross',g,pair
  if g<other_min:return 'near',g,pair
  return 'pass',h[1:].min(),g
def score_spans(h,sp,step=1):
 obs=meshgap(h,sp,step)
 cross=crossgaps(sp,step)
 gk=min(obs,key=lambda k:obs[k][0])
 ck=min(cross,key=lambda k:cross[k][0]) if cross else None
 # extension from F6 plug is constrained straight for 2.70 mm
 lengths={k:sum(length(sp[k+x]) for x in 'agb')+(2.7 if k=='56' and h.arm=='F' else 0.) for k in ['01','12','23','34','45','56']}
 if h.arm=='F':lengths['CAM']=sum(length(p) for k,p in sp.items() if k[0]=='C')
 return (obs[gk][0],gk,cross[ck][0] if ck else 4.,ck,lengths),obs,cross
def histogram(bank,a):
 folder=D2/'routes';folder.mkdir(exist_ok=True)
 out={}
 with open(folder/('curve_grid_'+a+'.csv'),'w',newline='',encoding='utf-8') as f:
  writer=csv.writer(f)
  writer.writerow(['span','angle_deg','length_mm','design_mm','abs_err_mm','R_min_mm','sdf_gap_mm','self_collision','energy','iterations'])
  for k,(ag,lines,tab) in bank.items():
   for row in tab:writer.writerow([k,*row])
   jump=vec(np.diff(lines,axis=0))
   out[k]=dict(n=len(ag),len_max_error=tab[:,3].max(),radius_min=tab[:,4].min(),gap_min=tab[:,5].min(),self_hits=int(tab[:,6].sum()),
     jump=jump.max(initial=0.),angle_min_radius=ag[tab[:,4].argmin()],angle_min_clearance=ag[tab[:,5].argmin()])
 return out
def screen_poses(arm,n=13,seed=146,bank_id=BANK):
 t=time.time()
 s=Scene(arm)
 bank=read_bank(arm,bank_id)
 qs=sequence(seed,n)
 # samples near end stops and Cartesian work heights, including sparsely visited corners
 extra=list(itertools.product(*limits.tolist()))
 qs=np.r_[qs,A(extra)]
 envelope=[];best={};tally=Counter()
 hg=histogram(bank,arm)
 t0=len(qs)
 from scipy.spatial.transform import Rotation
 for i,q in enumerate(qs):
  stat,dist,info=s.test(q)
  tally[stat]+=1
  vals=[i,*q.round(6),stat,round(dist,5)]
  if stat=='pass':
   h=Harness(arm,q)
   sp=splines(arm,q,bank)
   (og,ok,cg,ck,lens),obs,cs=score_spans(h,sp,1)
   for category,sets in [('obstacle',obs),('pair',cs)]:
    for key,(g,v) in sets.items():
     tag=category+'_'+key
     if tag not in best or g<best[tag]['gap']:best[tag]=dict(index=i,gap=g,point=v,q=q)
   if min(og,cg)<0:tally['cable_contact']+=1
   if min(og,cg)<.25:tally['cable_near']+=1
   vals.extend([round(info,4),round(og,5),ok,round(cg,5),ck,*np.round(list(lens.values()),4),round(s.rad(),3)])
  else:vals.extend([str(info) if info is not None else '']+['']*(11+(1 if arm=='F' else 0)))
  envelope.append(vals)
  if (i+1)%1024==0:print(arm,i+1,t0,tally,round(time.time()-t,1),flush=True)
 folder=D2/'routes';folder.mkdir(exist_ok=True)
 with open(folder/('poses_'+arm+'.csv'),'w',newline='',encoding='utf-8') as f:
  w=csv.writer(f)
  head=['i','q1','q2','q3','q4','q5','q6L','status','test_mm','gap_capped_at_4_or_failed_pair','wire_to_mesh_mm','lead','different_leads_mm','pair','01_mm','12_mm','23_mm','34_mm','45_mm','56_mm']+(['cam_mm'] if arm=='F' else [])+['radius_mm']
  w.writerow(head)
  assert all(len(r)==len(head) for r in envelope)
  w.writerows(envelope)
 vv=[row for row in envelope if row[7]=='pass']
 m0=[r[14:-1] for r in vv]
 rg=A(m0)
 stats=dict(counts=dict(tally),n=len(qs),sobol=2**n,seed=seed,custom=7,corners=len(extra),table4_mm=True,body2_mm=True,adjacent_checked_separately=True,
        motions_may_not_be_combined_arbitrarily=True,wire_lengths_min_mm=rg.min(axis=0),wire_lengths_max_mm=rg.max(axis=0),
        arm_radial_bound_sampled_mm=max(r[-1] for r in vv),closest=best,curve=hg)
 print(arm,dict(tally),min(z['gap'] for z in best.values()),rg.min(axis=0),rg.max(axis=0),round(time.time()-t,1),flush=True)
 save_json(folder/('envelope_'+arm+'.json'),stats)
 return stats
from collections import Counter
if __name__=='__main__':
 for a in sys.argv[1]:screen_poses(a,*[int(t) for t in sys.argv[2:4]])
