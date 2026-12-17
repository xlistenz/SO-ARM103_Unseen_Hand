"""Matched-slicer counterfactuals. Reference A is a virtual combination, not certification
that the stock parts can be fitted together. No camera installed in any reference.
Only A has the 52 mm unmodified wrist. B keeps all of the production features."""
from build import *
from dyn import *
from pathlib import Path
import csv
base=TMP/'stockA'
here=Path('03_analysis')/'comparison'
here.mkdir(exist_ok=True)
def provision():
 from rig import stock,REFPC,PRINTED,pinfo,mesh
 from gripper import src,seat,translate_jaw,go
 center=text_json(TMP/'final_studio'/'centers.json')
 db={}
 for arm in 'LF':
  for part in REFPC+(['roll','handle','trigger'] if arm=='L' else []):
   i,n,u=pinfo(part)
   db[arm+PRINTED[part]]=(stock(part),i,u)
 M=GR0@T(0,0,52.-61.8)
 db['F50']=(go(src('075'),seat(8)),5,M)
 db['F60']=(src('012'),5,M)
 db['F61']=(go(src('040'),seat(7)),5,M@R('z',(40.-84.)*10/PITCH))
 for s,rot in [('R',np.eye(4)),('L',R('z',180))]:
  for nick,n,i in [('62','025 Clamp (D6.2)',5),('63','030',6),('64','100',44),('65','050',43)]:
   db['F'+nick+s]=(src(n),5,M@rot@(translate_jaw(40.) if i!=43 else np.eye(4))@seat(i))
 plates=[];parts={}
 for j in range(3,9):
  batch=[]
  for nm,info in center.items():
   if info['plate']!=j:continue
   k=handle(nm)
   if k not in db:continue
   s,n,t=db[k]
   orient=A(info['source']);conf=info['config'].copy()
   tri=mesh(s).apply_transform(orient)
   xy=info['xy'] if k!='F50' else [201.,87.]
   batch.append(dict(name=k,mesh=tri,xy=xy,settings=conf,source=orient))
   parts[k]=dict(node=n,tr=t)
   print(k,len(tri.faces),tri.extents.round(1),tri.is_volume,flush=True)
   assert tri.is_volume
  plates.append(('A '+TITLES[j-1],batch))
 assert set(parts)==set(db)
 base.mkdir(exist_ok=True)
 plate_check(plates)
 save_json(base/'centers.json',pack(base/'matched.3mf',plates))
 save_json(base/'transforms.json',parts)
def run():
 studio(base,'matched.3mf','results.3mf',0,timeout=2000)
 audit(base)
def analyse():
 from stiffness import anchor,rows as exchange
 from rig import straight
 from trial import testset,history,demand
 from ledger import components
 Adata=text_json(base/'weights.json')
 Bdata=text_json(TMP/'bench7'/'weights.json')
 Cdata=text_json(TMP/'final_studio'/'weights.json')
 trans=text_json(base/'transforms.json')
 C={handle(k):v for k,v in Cdata['parts'].items() if k[0]!='Q'}
 B={k:(Bdata['parts'][k+'_T'] if k[1:] in ('20','30') else v) for k,v in C.items()}
 tab={};items=[];out=[]
 for tag,data in [('A',Adata['parts']),('B',B),('UH',C)]:
  tab[tag]={}
  for arm in 'LF':
   raw=anchor(arm)
   if tag=='B':raw=exchange(arm,'T','T',raw,Bdata['parts'])
   if tag=='A':
    from copy import deepcopy
    # Standardised non-print mass. Move just the F6 package toward J5 by 9.8 mm.
    raw=deepcopy(raw)
    raw=[r for r in raw if r['kind']!='PETG' or r['id'] in data]
    for r in raw:
     if r['kind']=='PETG':
      k=r['id'];v=data[k];tr=A(trans[k]['tr']);rot=tr[:3,:3]
      r.update(node=trans[k]['node'],g=v['g'],com=pts(tr,v['com']),inertia=rot@A(v['inertia'])@rot.T)
     elif arm=='F' and (r['id'].startswith(('F6','FM6','bearing','rail'))):
      r['com']=A(r['com'])+[0.,0.,9.8]
   for k,v in sorted(data.items()):
    if not k.startswith(arm):continue
    info=next(r for r in raw if r['id']==k)
    assert abs(info['g']-v['g'])<1.e-5
    items.append([tag,k,v['g'],v['extra_g'],v['model_share_s'],info['node'],*info['com'],*A(info['inertia'])[np.triu_indices(3)]])
   def group(y):return sum(r['g'] for r in raw if y(r))
   links=group(lambda r:r['id'] in (arm+'20',arm+'30'))
   fixed=group(lambda r:r['kind']=='PETG' and r['node']==0)
   tip=TCP+[0.,0.,9.8 if tag=='A' else 0.]
   qp=straight()
   mm=grouped(raw,100. if arm=='F' else 0.,tip)
   dg=gravity(batch(qp),mm)[0]
   f=components(raw)
   row=dict(groups=f,installed_g=sum(f.values()),net_g=f['PETG'],links_g=links,fixed_print_g=fixed,moving_print_g=f['PETG']-fixed,
        at_wrist_g=group(lambda r:r['node']>=5),straight_q=qp,straight_static_Nm=dg,x_mm=project(qp,tip)[0,0] if arm=='F' else None,
        extra_g=sum(v['extra_g'] for k,v in data.items() if k.startswith(arm)),
        model_seconds_share=sum(v['model_share_s'] for k,v in data.items() if k.startswith(arm)))
   if arm=='F':
    row['same_angle_100g_tip_peak_static_Nm']={}
    for trial in testset():
     h=history(trial,25)
     m0=grouped(raw)
     stat=gravity(h['nodes'][:6],m0)
     on=h['on']
     stat[on]=gravity(h['nodes'][:6,on],mm)
     row['same_angle_100g_tip_peak_static_Nm'][trial.name]=abs(stat).max(axis=0)
   tab[tag][arm]=row
   out.append([tag,arm,links,f['PETG'],fixed,f['PETG']-fixed,row['at_wrist_g'],row['installed_g'],dg[1],row['x_mm'],row['extra_g'],row['model_seconds_share']])
   print(tag,arm,np.round(out[-1][2:9],3),flush=True)
 tab['notes']=['Matched X1C PETG profiles. A = SO101 stock with XIAO plate, RB9.012, .025 D6.2, .030, .040, .050, .075 and .100; no camera or spacer. Proxy only. Stock F6 and rails 9.8 mm closer to J5. B = UH features and non-optimized T links with matching entrance grooves on isolated comparison plates. UH = delivered slices.',
  'Hardware mass held constant to isolate design changes. A is a digital proxy: no claim stock hardware fits the restricted kit. Equally angled reference motions with 100 g at tip. L torque includes only its own weight and assumes no hand load. Cables and PCB position based on UH. Plate start times excluded from allocated seconds.',
  'Individual printed centre and inertia in joint node coordinates; g, mm and g mm2. The full sliced baseline A and comparison B link data contain Bambu support totals. Times per item are estimates weighted by nominal path duration.']
 save_json(here/'references.json',tab);save_json(here/'A_weights.json',Adata);save_json(here/'candidates_weights.json',Bdata)
 for filename,hdr,rows in [('by_component','reference,part,g,extra_g,allocated_s,joint,x,y,z,Ixx,Ixy,Ixz,Iyy,Iyz,Izz',items),('comparison','reference,arm,link_g,net_g,base_PETG_g,moving_PETG_g,from_J5_g,installed_g,straight_J2_Nm,X_mm,extra_g,allocated_s',out)]:
  with (here/(filename+'.csv')).open('w',newline='',encoding='utf-8-sig') as f:
   w=csv.writer(f);w.writerow(hdr.split(','));w.writerows(rows)
if __name__=='__main__':
 for k in sys.argv[1:]:
  if k=='stage':provision()
  elif k=='slice':run()
  elif k=='compare':analyse()
  else:raise KeyError(k)
