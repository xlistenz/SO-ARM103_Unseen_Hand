"""Decompose sampled rigid-body demands into a compact, bounded weight calculator.

For a fixed trajectory, each joint load is the sum of signed group contributions.
Signed static and dynamic envelopes are piecewise linear plus the drag reserve.
Only discard rows dominated everywhere on the stated mass box. This is a
sensitivity calculation, not a replacement for measuring motor or contact loads.
"""
from trial import *
from itertools import product
import csv
keys=['plastic','motor','wire','shaft','bearing','screw','cam','lead','load']
lo=np.array([275,40,1,5,.5,12,0,0,10.])
hi=np.array([700,80,14,85,6,55,90,45,150.])
def groups():
 rows=text_json(D3/'optional_camera_F.json')
 kinds={'PETG':'plastic','motor':'motor','wire':'wire','shaft':'shaft','bearing':'bearing','screw':'screw'}
 out={i:[] for i in keys[:-1]}
 for r in rows:
  if r['kind']=='PCB':
   assert r['node']==0
   continue
  k=kinds.get(r['kind'])
  if not k:
   assert r['kind']=='option'
   k='cam' if r['id']=='CAM' else 'lead'
  out[k].append(r)
 grams=[sum(r['g'] for r in out[i])/(6. if i in ['motor','wire'] else 1.) for i in out]
 return list(out.values()),A(grams+[100.])
def matrix(tr,h,groups,grams,block=None):
 # Inertia tensors must scale with each corresponding mass.
 s=[];d=[]
 for items,m in zip(groups,grams):
  mass=grouped(items)
  d.append(motion(h['q'][:,:5],h['qd'][:,:5],h['qdd'][:,:5],mass)/m)
  s.append(gravity(h['nodes'][:6],mass)/m)
 a,b=[demand(tr,h,x) for x in (0.,100.)]
 if block is not None:
  from block_test import sliced
  b=sliced(tr,h,block,rescale=100.,raw=True)
 s.append((b['static']-a['static'])/100.)
 d.append((b['dyn']-a['dyn'])/100.)
 s,d=[np.stack(x,axis=-1) for x in (s,d)]
 mat=RESERVE*np.concatenate([s,-s,d,-d],axis=0)
 mat[:,:,-1]+=np.tile(h['on'],4)[:,None]*G*ECC*1.e-6
 return mat
def reduce_rows(a,base):
 # For all w in [lo,hi], max((row-winner).w) occurs at a box vertex.
 # Remove exact duplicates first, and do not infer any ordering from time samples.
 keep=[];idx=np.arange(len(a));m=(lo+hi)/2.;r=(hi-lo)/2.
 for w in (base,m,lo,hi,*product(*zip(lo,hi))):
  i=int(np.argmax(a@w))
  if i in keep:continue
  keep.append(i)
  b=a[idx]-a[i]
  idx=idx[(b@m+abs(b)@r)>1.e-14]
  if not len(idx):break
 # Include all undominated rows, even those peaking only inside the box.
 return np.unique(np.r_[np.asarray(keep,dtype=int),idx])
def evalrows(mat,w):
 return DRAG+np.array([(ar@w).max() for ar in mat])
def grip():
 with (D3/'grip/contact_sensitivity.csv').open(encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
 scale={};cols=['trial_field_N_per_jaw','force_each_rack_N','tau_Nm','lug4_raw','lug2_raw','lug1_raw','tooth4_raw']
 offsets={}
 for r in rows:
  label=r['case']
  key='/'.join([r['mu_face'],r['mu_rail']]+[str(int(float(r['cg_'+k]))) for k in 'xyz'])
  scale.setdefault(label,{})[key]=[float(r[i]) for i in cols]
  rail=float(r['mu_rail'])
  offsets[r['mu_rail']]=(.18*rail+.13)/(1.-rail*(2.*9.7/14.+.5*np.tan(np.deg2rad(20))))
 assert len(scale)==9 and all(len(v)==120 for v in scale.values())
 return dict(cols=cols,offset=offsets,scenarios=scale)
def blocks(cfg,items,full,base,rng):
 from block_test import desktop,BD,grip
 from lowdesk import pair,FLAT
 from types import SimpleNamespace
 data=text_json(Path('05_bambu/blocks/mass_time.json'))['parts']
 meta=text_json(BD/'report.json')['cases']
 lowcases=text_json(FLAT/'report.json')['cases']
 data['XX - Ref']=dict(g=100.,com=[0.,0.,17.],inertia=box_inertia(100.,pair()[0].object))
 c=text_json(D3/'grip/pinion.json')
 limits={p:next(z for z in reversed(c) if z['pins']==p) for p in [1,2,4]}
 out={};tests={}
 for key,v in sorted(data.items()):
  code=key[:2]
  if code=='XX':
   code='ref'
   spec=dict(scenarios=cfg['scenarios'],grip=cfg['grip']['scenarios'])
  else:
   spec=out[code]=dict(g=v['g'],scenarios={},grip={})
  tests[code]={}
  cases=[] if code=='ref' else list(zip(desktop(),testset()))
  cases.append((pair()[int(code!='ref')],SimpleNamespace(name='flat_160')))
  for tr,orig in cases:
   h=history(tr,100);k=orig.name
   if k=='flat_160':
    p=lowcases[code]
    b=dict(nominal=p['nominal'],additional_cam=p['cam_Nm'],heavier_arm=p['heavy_Nm'],rescale=p['loads'])
   else:b=meta[tr.name]['cases'][code]
   a=matrix(tr,h,items,full,v)
   small=[np.unique(a[reduce_rows(a[:,j],base),j].round(13),axis=0) for j in range(5)]
   spec['scenarios'][k]=[z.tolist() for z in small]
   gr=spec['grip'][k]={}
   entry=b['nominal'].copy()
   entry.update(g=100.,inertia=A(entry['inertia'])*(100./v['g']),cg=A(entry['cg']))
   for sc in grip(tr,h,entry,limits)['scenarios']:
    label='/'.join([str(sc['face']),str(sc['rail'])]+[str(int(round(y))) for y in sc['delta']])
    if label not in cfg['grip']['scenarios']['near_160']:continue
    gr[label]=[round(float(sc[p]),9) for p in ['normal_N','rack_N','tau_Nm','lug4','lug2','lug1','tooth']]
   assert len(gr)==120
   errors=[]
   w=base.copy();w[-1]=v['g']
   errors.extend(abs(evalrows(small,w)-A(b['nominal']['reserved_axis_Nm'])))
   for z,key2 in [([*base[:6],30,15,v['g']],'additional_cam'),([base[0]*1.05,60,8,*base[3:-1],v['g']],'heavier_arm')]:
    errors.append(abs(evalrows(small,A(z)).max()-b[key2]))
   for m,value in b['rescale'].items():
    w[-1]=float(m);errors.append(abs(evalrows(small,w).max()-value))
   wt=np.vstack([rng.uniform(lo,hi,(256,9)),list(product(*zip(lo,hi)))])
   for i,mat in enumerate(small):
    for sl in np.array_split(wt,8):
     errors.append(abs((a[:,i]@sl.T).max(axis=0)-(mat@sl.T).max(axis=0)).max())
   tests[code][tr.name]=dict(samples=len(h['on']),retained=list(map(len,small)),maximum_discrepancy_Nm=max(errors))
   assert max(errors)<1.e-8
   print(code,k,max(errors),flush=True)
 return out,tests
def build():
 items,full=groups();base=full.copy();base[6:8]=0.
 models=text_json(OUT/'trial_torque.json');compare=text_json(OUT/'registration.json')['cases']
 cfg=dict(keys=keys,lo=lo.tolist(),hi=hi.tolist(),nominal=base.tolist(),limit=TRATED,drag=DRAG,
          scenarios={},grip=grip(),hz=100)
 report={};rng=np.random.default_rng(52479)
 for tr in testset():
  h=history(tr,100);n=len(h['on']);k=tr.name
  a=matrix(tr,h,items,full);small=[]
  for j in range(5):
   idx=reduce_rows(a[:,j],base)
   small.append(np.unique(a[idx,j].round(13),axis=0))
  cfg['scenarios'][k]=[z.tolist() for z in small]
  def predictions(w):return evalrows(small,w)
  errors=[]
  for load in (50,100,110,125):
   w=base.copy();w[-1]=load
   errors.extend(abs(predictions(w)-A(models[k][str(load)]['reserved'])))
  errors.extend(abs(predictions(full)-A(models[k]['optional_camera_F']['reserved'])))
  for mode,patch in [('standard',{}),('material5',{0:1.05}),('motors60',{1:60/55}),('wires8',{2:8/5}),('combined',{0:1.05,1:60/55,2:8/5})]:
   w=base.copy()
   for j,f in patch.items():w[j]*=f
   errors.append(abs(predictions(w).max()-compare[k]['torque_100g_Nm'][mode]))
  wtest=np.vstack([rng.uniform(lo,hi,(256,9)),list(product(*zip(lo,hi)))])
  for i,mat in enumerate(small):
   for sl in np.array_split(wtest,8):
    delta=(a[:,i]@sl.T).max(axis=0)-(mat@sl.T).max(axis=0)
    errors.append(abs(delta).max())
  for weights in wtest[:5]:
   rows=[]
   for g,group in enumerate(items):
    mult=weights[g]/full[g]
    for r in group:
     rows.append(dict(r,g=r['g']*mult,inertia=A(r['inertia'])*mult))
   errors.extend(abs(predictions(weights)-demand(tr,h,weights[-1],rows)['summary']['reserved']))
  report[k]=dict(samples=n,all_rows=4*n*5,retained=list(map(len,small)),maximum_discrepancy_Nm=max(errors))
  print(k,report[k],flush=True)
  assert max(errors)<1.e-8
 cfg['blocks'],btest=blocks(cfg,items,full,base,rng)
 save_json(OUT/'reweigh_validation.json',dict(method='Each reference trajectory checked against 4 payloads, camera and five alternate sets of masses. Also 5 fresh full dynamics solves and comparison of signed extrema at all 512 mass-box corners plus 256 interior points. Fixed geometry and mass distribution in each group. Same corner and random comparisons for separate test blocks, with three mass sets plus all alternate payloads. No hardware.',tests=report,blocks=btest))
 (OUT/'mass_basis.json').write_text(json.dumps(cfg,separators=(',',':')),encoding='utf-8')
 print('size', (OUT/'mass_basis.json').stat().st_size)
if __name__=='__main__':build()
