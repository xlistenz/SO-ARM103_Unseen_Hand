"""Additional two-arm cable checks at 100 Hz using the exact trial histories.
The box and workstations are tested against the F leads. Within each arm include the
servo harness, camera lead reservation (F only), tabletop, clamps and plug regions.
"""
from clear_bank import *
from cycle import furniture,history,testset,tm
from lowdesk import pair
from block_test import desktop
from threadpoolctl import threadpool_limits
DST=out/'paths'
def run(arm):
 tic=time.monotonic()
 fields=caches(arm);bank=read_bank(arm,'d5')
 base={p.name:sha(p) for p in (D/'bank').glob(arm+'_*.npz')}
 print('loaded',arm,round(time.monotonic()-tic,2),flush=True)
 DST.mkdir(exist_ok=True,parents=True);rep={};cache={}
 for trial in pair()+testset()+desktop():
  key=trial.name
  h=history(trial,100);angles=h['q' if arm=='F' else 'leader']
  dest=DST/(arm+'_'+key+'.csv')
  obj=model({'item':tm.creation.box(extents=trial.object)})
  scene=furniture(trial);fixed=[(np.eye(4),model(scene))] if scene else []
  table=[];s=hashlib.sha256()
  for piece in (angles,h['width'],h['box'],h['on'],h['stage']):s.update(np.asarray(piece).tobytes())
  stamp=hashlib.sha256(json.dumps([base,s.hexdigest(),sha(Path(__file__)),sha(Path(__file__).with_name('clear_bank.py'))],sort_keys=True).encode()).hexdigest()
  meta=dest.with_suffix('.json')
  if meta.is_file() and dest.is_file():
   old=json.loads(meta.read_bytes())
   if old['stamp']==stamp and old['sha256']==sha(dest):
    print('checked',key,old['frames'],flush=True);rep[key]=old;continue
  for i,q in enumerate(angles):
   if arm=='F':
    extra=[(h['box'][i],obj),*fixed];token=(key,q.tobytes(),h['box'][i].tobytes())
   else:
    extra=None;token=q.tobytes()
   if token not in cache:
    values,names,z=evaluate(arm,q,bank,fields,cap=.90,tol=.003,extra=extra)
    cache[token]=z if arm=='F' else z+['','','']
   z=cache[token]
   row=[i,h['t'][i],h['stage_names'][h['stage'][i]],int(h['on'][i]),*z]
   assert len(row)==13
   table.append(row)
   if i and i%1000==0:print(arm,key,i,round(time.monotonic()-tic,1),'min',min(x[4]for x in table),flush=True)
  with dest.open('w',encoding='utf-8-sig',newline='') as f:
   w=csv.writer(f);w.writerow('frame,t_sec,stage,loaded,wire_body_mm,span,object,wire_pair_mm,pair,segments,external_mm,external_span,external_object'.split(','));w.writerows(table)
  def stats(rows):
   a=min(rows,key=lambda x:x[4]);b=min(rows,key=lambda x:x[7])
   c=min(rows,key=lambda x:x[10]) if arm=='F' else None
   return dict(count=len(rows),body=[a[4],a[5],a[6],a[0]],cross=[b[7],b[8],b[0]],extra=[c[10],c[11],c[12],c[0]] if c else None)
  d=dict(stamp=stamp,frames=len(table),segments=sum(t[9] for t in table),sha256=sha(dest),arm=arm,case=key,all=stats(table),loaded=stats([v for v in table if v[3]]),
       stages={k:stats([v for v in table if v[2]==k]) for k in dict.fromkeys(r[2] for r in table)})
  d['clear']=min(d['all']['body'][0],d['all']['cross'][0],d['all']['extra'][0] if arm=='F' else 4.)>0.
  outtxt=json.dumps(d,default=lambda x:x.item(),allow_nan=False,indent=1)
  meta.write_text(outtxt,encoding='utf8');rep[key]=json.loads(outtxt)
  print('finished',key,d['all'],round(time.monotonic()-tic,1),flush=True)
  if arm=='F':cache.clear()
 assert len(rep)==14
 bundle=dict(arm=arm,hz=100,cases=rep,sources=base,frames=sum(h['frames'] for h in rep.values()),
    segments=sum(h['segments'] for h in rep.values()),cap_body_mm=.90,cap_pair_mm=3.,cap_item_mm=6.,chord_expansion_max_mm=.003,all_clear=all(h['clear'] for h in rep.values()),
    method='Continuous distance along piecewise linear segments, sampled in time. Reporting caps are lower bounds. Environment includes workpiece and divider or raised platform where applicable on the follower side. Duplicate inputs share a result. No intersample, manufacturing or physical performance guarantee.')
 (DST/(arm+'.json')).write_text(json.dumps(bundle,indent=1,allow_nan=False),'utf8')
 print(arm,bundle['frames'],bundle['all_clear'],flush=True)
if __name__=='__main__':
 with threadpool_limits(limits=1):
  for arm in sys.argv[1] if len(sys.argv)>1 else 'FL':
   run(arm);gc.collect()
