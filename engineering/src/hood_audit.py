"""Differential checks of the 24 installed wire hoods with unchanged copper envelopes.
All shapes are in millimetres. Gap values capped at LIMIT. Only adjacent/own nodes
for the rigid sweep. Probe the sleeve ends and straight runs with real cable radii.
Global motion tests are separate. No clearance allowance for part distortion.
"""
from lace import *
from shadecheck import linkbase
from illustrate import plugmodels
from trace3d import caps_check
from rangecheck import Item,compound
from collections import defaultdict
from pathlib import Path
import os,time,csv
LIMIT=1.5
def localpath(a,seg,q,b):
 j=FLEX[seg]
 t,arr=b[seg][:2];p=upsample(t,arr,q[j-1])
 if seg=='C12':
  t2,arr2=b['C12s'][:2]
  p=sub(p,upsample(t2,arr2,q[0]),1.-np.cos(np.deg2rad(q[1])))
 return p
def nearest(path,rad,cap):
 if len(path)<2:return LIMIT
 # Crop at the axial ends conservatively (any segment whose centre can approach).
 lo=cap.b0-rad-LIMIT-.1;hi=cap.b1+rad+LIMIT+.1
 near=np.where(np.all((np.minimum(path[1:],path[:-1])<=hi)&(np.maximum(path[1:],path[:-1])>=lo),axis=1))[0]
 if len(near)==0:return LIMIT
 active=path[near[0]:near[-1]+2]
 broad=caps_check(active,rad,{'cap':cap},cap=LIMIT,tol=.020)[0]
 return broad if broad>.35 else caps_check(active,rad,{'cap':cap},cap=LIMIT,tol=.002)[0]
def report(arm,step=1.,rigid=.5):
 t0=time.monotonic();base=installed(arm);base.update(plugmodels(arm))
 lids=[k for k in base if k[:1]==arm and k[1:] in IDX and base[k]['label'] in ('BUS','BUS_S','CAM','CAM_S')]
 assert len(lids)==(16 if arm=='F' else 8)
 bank=stockbank(arm)
 shapes=linkmeshes(base,40.)
 nodes=defaultdict(dict)
 for k,x in shapes.items():nodes[base[k]['node']][k]=x
 obs={n:Item(compound(m.values())) for n,m in nodes.items()}
 rows=[];summ={}
 def test(k,kind,ref,arr):
  q,i=min(arr)
  rows.append([k,kind,ref,len(arr),round(q,6),i])
  return dict(n=len(arr),gap_mm=q,at=i,ref=ref)
 fixed=splines(arm,SHOW,bank)
 def angles(j):return np.unique(np.r_[seq(j,step),SHOW[j-1]]) if j else [0.]
 for k in sorted(lids):
  item=base[k];n=item['node'];c=Item(item['mesh']);rel=inv(A(item['tr']))
  records=defaultdict(list)
  for seg,_ in IDX[k[1:]]:
   j=FLEX[seg];r=2. if seg.startswith('C') else 1.6
   checks=[]
   for v in angles(j):
    for extra in ([0,30,-60,-82,78] if seg=='C12' else [0]):
     q=SHOW.copy()
     if j:q[j-1]=v
     if seg=='C12':q[1]=extra
     ns=fk(q)
     p=pts(rel@inv(ns[n])@ns[PARENT[seg]],localpath(arm,seg,q,bank))
     checks.append((nearest(p,r,c),(v,extra)))
   records['flex'].append(test(k,'flex',seg,checks))
  # All fixed straights in the same pose, including the line underneath the clip.
  for seg,p in fixed.items():
   if not (seg.endswith('g') or seg.startswith('CG')):continue
   v=pts(rel@inv(fk(SHOW)[n]),p)
   d=nearest(v,2. if seg[0]=='C' else 1.6,c)
   if d<LIMIT:records['run'].append(test(k,'run',seg,[(d,0)]))
  own=Item(shapes[k]);parent=linkbase(k)
  for ref,m in nodes[n].items():
   if ref in (k,parent):continue
   if np.any(m.bounds[1]<own.b0-LIMIT) or np.any(m.bounds[0]>own.b1+LIMIT):continue
   other=Item(m);d=min(LIMIT,own.distance(other))
   if d<LIMIT:records['same'].append(test(k,'same',ref,[(d,0)]))
  for adj in (n-1,n+1):
   if adj not in nodes:continue
   hinge=max(n,adj);checks=[]
   for ang in seq(hinge,rigid):
    m=J[hinge]@R('z',ang)
    own.update(inv(m) if adj>n else m)
    d=LIMIT if own.lower(obs[adj])>=LIMIT else min(LIMIT,own.distance(obs[adj]))
    checks.append((d,ang))
   records['joint'].append(test(k,'joint','J'+str(hinge),checks))
  # These parts also share the parallel tool frame with opening-dependent motion.
  if k=='F52':
   own.update(np.eye(4));checks=[]
   dynamic={ref:Item(base[ref]['mesh']) for ref in nodes[n] if ref.startswith(('F61','F62','F63','F64'))}
   for width in np.arange(0.,84.01,.5):
    d=LIMIT
    for ref,other in dynamic.items():
     other.update(change_width(ref,width)@base[ref]['tr'])
     if own.lower(other)<d:d=min(d,own.distance(other))
    checks.append((d,width))
   records['width'].append(test(k,'width','opening mm',checks))
  summ[k]=dict(records);print(k,{g:round(min(e['gap_mm'] for e in rs),4) for g,rs in records.items()},round(time.monotonic()-t0,1),flush=True)
 root=Path('02_mechanism/routes')
 with (root/('hood_'+arm+'.csv')).open('w',encoding='utf-8-sig',newline='') as out:
  w=csv.writer(out);w.writerow(['code','test','against','samples','gap_mm_upper_cap_1.5','at']);w.writerows(rows)
 save_json(root/('hood_'+arm+'.json'),dict(arm=arm,hoods=summ,limit_mm=LIMIT,bus_radius_mm=1.6,cam_radius_mm=2.,angular_step_deg=rigid,flex_step_deg=step,
           shoulder_yaw_pitch_check_deg=[0,30,-60,-82,78],note='Own rigid node excluding mating parent, nearest adjacent nodes including physical plug blocks, local flex sections and all straight runs at SHOW. Mesh approximation. Outside and service motion are separate.'))
if __name__=='__main__':
 if os.environ.get('UH_OVERLAY')!='H' and not os.environ.get('UH_REBUILT'):raise RuntimeError('Select the installed long covers.')
 for a in sys.argv[1]:report(a,*map(float,sys.argv[2:4]))
