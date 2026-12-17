"""Check shroud travel with cables in situ and straight extraction with & without caps.
This is independent of the pair clearance under motion. Only the installed service pose
is tested. A real cable can move. Do not treat a hit with a fixed lead as clearance.
"""
from service import *
from illustrate import plugmodels
from hood_audit import nearest
from collections import defaultdict
from pathlib import Path
import sys
def validate(a):
 data=installed(a)
 poses=topose(data,SHOW)
 bodies={k:Item(d['mesh']) for k,d in data.items()}
 for k,v in bodies.items():v.update(poses[k])
 bodies.update(fixtures(a))
 pls=plugmodels(a)
 for k,z in pls.items():
  b=Item(z['mesh']);b.update(fk(SHOW)[z['node']]@z['tr']);bodies[k]=b
 leads=splines(a,SHOW,read_bank(a,'d5'))
 tags=sorted(k for k,d in data.items() if d['label'] in LABELS)
 report={};ns=fk(SHOW)
 for k in tags:
  par=parents(a,k);v=Item(data[k]['mesh'])
  def move(shift):return poses[k]@T(*shift)
  def path_one(shifts,omit=()):
   rigid=[];flex=[];bed=[]
   for j,xyz in enumerate(shifts):
    v.update(move(xyz))
    bed.append([np.min(pts(v.tr,v.m.vertices)[:,2]),j,xyz])
    gap,dst=clearance(v,bodies,{k,*omit}|({par} if xyz[2]<=2.25 else set()),10.)
    rigid.append([gap,dst,j,xyz])
    score=[(nearest(l,2. if seg.startswith('C') else 1.6,v),seg) for seg,l in leads.items()]
    g,s=min(score)
    flex.append([g,s,j,xyz])
   return dict(steps=len(shifts),body=min(rigid),bed=min(bed),lead=min(flex),first_hit=next((p for p in flex if p[0]<.002),None))
  tracks={'standard':[[float(-max(0.,h-3.)),0.,float(min(h,3.))] if k[1:]=='03' else [0.,0.,float(h)] for h in np.arange(0.,18.001,.25)]}
  if k[1:]=='03':
   for height in [5.,7.,9.,11.,13.,15.]:
    tracks['lift%02d'%height]=[[0.,0.,float(q)] for q in np.arange(0,height+.001,.25)]+[[-float(q),0.,height] for q in np.arange(.25,15.001,.25)]
   tracks['free_base']=[[0.,0.,float(q)] for q in np.arange(0.,32.001,.25)]
  report[k]={}
  for tag,path in tracks.items():
   rec=path_one(path);report[k][tag]=rec
   print(k,tag,*[str(rec[c][:2]) for c in ['body','lead','bed']],flush=True)
  if min(report[k]['standard'][x][0] for x in ('body','lead'))<.01 and k[1:]!='03':
   for i,(dx,dy) in enumerate([(0.,.3),(0.,-.3),(.4,0.),(-.4,0.),(.7,0.),(-.7,0.)]):
    line=[[float(dx*max(h-2.5,0.)),float(dy*max(h-2.5,0.)),float(h)] for h in np.arange(0.,18.001,.25)]
    rec=path_one(line);report[k]['angle%d'%i]=rec
    print(k,'angle%d'%i,*[str(rec[c][:2]) for c in ['body','lead','bed']],flush=True)
    if all(rec[u][0]>.25 for u in ['body','lead','bed']):break
  save_json(D2/('clear_service_'+a+'.json'),dict(pose=SHOW,hoods=report))
 plug={}
 for n,remove,sel in [('22',['22'],'J3-'),('32',['32'],'J4-'),('J5',['42','43'],'J5-'),('22/23',['22','23'],'J3-'),('32/33',['32','33'],'J4-')]:
  obs={k:z for k,z in bodies.items() if k not in pls and k not in [a+x for x in remove]}
  scan=exits(a,data,SHOW,obs,(8.8,4.2,5.7))
  plug[n]=scan[sel];print(n,sel,min(d[1] for d in scan[sel]),flush=True)
 save_json(D2/('clear_service_'+a+'.json'),dict(pose=SHOW,hoods=report,with_cover_removed=plug,step=.25,
  limit='Rigid plug projections and fixed cable envelopes after releasing tabs. No hand, dynamic cable or flexible snap deflection included. Normal lift is in local cap axes.'))
if __name__=='__main__':
 for a in sys.argv[1]:validate(a)
