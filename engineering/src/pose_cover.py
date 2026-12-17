"""Paired orthographic occlusion tests at the same measured-in-CSV poses of 10 digital paths.
Every arm rendered separately. Rigid CAD, lead geometry, same switches & view in each pair.
Labels are pixel areas, not cable length, safety factors or a user's perceived visibility.
"""
from coverview import *
from pathlib import Path
import hashlib,os
from functools import lru_cache
import csv,json
import gc,numpy as np
# The short foot is regenerated from its sketch if only the H-version cache is on disk.
@lru_cache(None)
def foot(name,short):
 from channel import cover,mesh
 return mesh(cover(mark=name,short=short),.018,.12)
def shortpart(a,k):
 label=registry(a)[k]['label']
 return foot('cam' if label.startswith('CAM') else 'bus',label.endswith('_S'))
def project(a,p,tag,eye,pitch=.24):
 ids=lidlist(a)
 wire=[a+'_'+k for k in ['01','12','23','34','45','56','CAM']]
 direction=eye/np.linalg.norm(eye)
 ex=np.cross([0.,0.,1.],direction);ex/=np.linalg.norm(ex)
 P=A([ex,np.cross(ex,direction),direction]).T/pitch
 tri=[];lids=[];cam=[]
 for k,v in p.items():
  m=(v.verts()@P,np.asarray(v.mesh.faces),wire.index(k)+1 if k in wire else 0)
  if k in ids:
   short=shortpart(a,k)
   assert short.volume+1<v.mesh.volume,(k,v.mesh.volume,short.volume)
   lids.append(((pts(v.tr,short.vertices)@P,np.asarray(short.faces),0),m))
  elif k.endswith('_CAM'):cam.append(m)
  else:tri.append(m)
 assert len(cam)==(1 if a=='F' else 0) and len(lids)==(16 if a=='F' else 8)
 ll,hh=[fn([fn(v[:,:2],axis=0) for v,_,_ in tri+cam],axis=0) for fn in (np.min,np.max)]
 origin=np.r_[ll-5,0.];W,H=np.ceil(hh-ll+10).astype(int)
 z=np.full((H,W),-np.inf,dtype=np.float32);idx=np.zeros((H,W),dtype=np.uint8)
 for v,f,col in tri:depth(v-origin,f,z,idx,col)
 def masked(zz,ii):
  n=[np.bincount(ii.ravel(),minlength=8)[1:]]
  for b in (0,1):
   saved=zz.copy();seen=ii.copy()
   for pair in lids:
    r,f,_=pair[b];depth(r-origin,f,saved,seen,0)
   n.append(np.bincount(seen.ravel(),minlength=8)[1:])
  return np.array(n).T*pitch**2
 count=masked(z,idx)
 if cam:
  v,f,col=cam[0];depth(v-origin,f,z,idx,col)
  virtual=masked(z,idx)
 else:virtual=count
 return count,virtual
def poses(path):
 with path.open(encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
 carry=np.flatnonzero([int(float(q['carried'])) for q in rows])
 left,right=carry[0],carry[-1];T=len(rows)-1
 # Equal weight for two unloaded approaches, three loaded and two unloaded returns.
 ipos=[0,left//2,left,(left+right)//2,right,(T+right)//2,T-(T-right)//6]
 assert len(set(ipos))==7 and min(ipos)>=0 and max(ipos)<=T
 for i,j in enumerate(ipos):
  r=rows[j]
  yield i,j,float(r['t_sec']),int(float(r['stage'])),int(float(r['carried'])),float(r['F_opening_mm']),{
   a:[float(r[f'{prefix}J{u}']) for u in range(1,6)]+[float(r['L6'])] for a,prefix in [('L','leader_'),('F','')]}
def summarize(packed):
 # axes: pose,arm,view,physical/reservation,wire,model.
 m=np.array(packed)
 assert m.shape==(7,2,12,2,7,3) and np.isfinite(m).all(),m.shape
 np.testing.assert_allclose(m[:,0,:,0],m[:,0,:,1])
 np.testing.assert_allclose(m[:,:,:,0,-1],0.)
 s=m[:,:,:,0].sum(3)
 q=s.sum(1)
 ext=m[:,:,:,1].sum((1,3))
 def table(z):return dict(open=z[...,0].mean(),foot=z[...,1].mean(),hood=z[...,2].mean(),gain=100*(1-z[...,2].sum()/z[...,1].sum()))
 def per(y):return [table(a) for a in y]
 diff=100*(1-q[:,:,2]/q[:,:,1])
 d=dict(L=table(s[:,0]),F=table(s[:,1]),BUS=table(q),BUS_CAM=table(ext),CAM=table(m[:,1,:,1,6]),
   phases=per(q),angles=per(q.transpose(1,0,2)),segments=per(m[:,:,:,0,:6].sum(1).transpose(2,0,1,3)),
   min_gain=float(diff.min()),max_gain=float(diff.max()),improved=int((diff>0).sum()),
   samples=int(diff.size),bus=q.round(4),with_cam=ext.round(4))
 return d
def survey_series(pitch=.24,keys=None):
 root=Path('03_analysis');raw=root/'reach'
 target=D/'poses';target.mkdir(exist_ok=True,parents=True)
 meta=json.loads((raw/'trial_torque.json').read_bytes())
 loc={'flat_160':root/'flat/flat_160.csv',**{k:raw/(k+'.csv') for k in meta}}
 for k,p in loc.items():
  if keys and k not in keys:continue
  output=target/(k+'.json')
  signature=hashlib.sha256(p.read_bytes()).hexdigest()
  if output.exists():
   q=json.loads(output.read_bytes())
   if q['signature']==signature and q['pitch']==pitch:continue
  started=time.monotonic()
  info=[];packets=[]
  for i,j,t,stage,on,w,joints in poses(p):
   info.append(dict(index=i,sample=j,s=t,stage=stage,load=on,width=w,angles=joints))
   out=[]
   for armcode in ['L','F']:
    body=arm(armcode,joints[armcode],w,cam=True)
    item=[project(armcode,body,az,circle(az,el),pitch) for az,el in METRIC_VIEW]
    out.append(item)
    del body
   packets.append(out)
   print(k,i,j,on,round(time.monotonic()-started,2),'s',flush=True)
  summary=summarize(packets)
  d=dict(key=k,source=p.as_posix(),signature=signature,pitch=pitch,views=METRIC_VIEW,snaps=info,metrics=summary,
         layout=['time_sample','arm_L_F','azimuth','physical_or_reservation','01_12_23_34_45_56_CAM','bare_short_extended'],
         values=np.round(packets,5))
  output.write_text(json.dumps(d,default=lambda x:x.tolist(),separators=(',',':'),allow_nan=False),'utf8')
  print(k,summary['BUS'],flush=True);gc.collect()
 if not all((target/(k+'.json')).exists() for k in loc):return
 results=[json.loads((target/(k+'.json')).read_bytes()) for k in loc]
 stack=np.array([e['values'] for e in results])
 assert stack.shape==(10,7,2,12,2,7,3)
 main=stack[:,:,:,:,0].sum((2,4));allw=stack[:,:,:,:,1].sum((2,4))
 def totals(g):
  v=g.reshape((-1,3)).mean(0)
  x=(1-g[...,2]/g[...,1])*100
  return dict(open=v[0],short=v[1],H=v[2],pct=100*(1-v[2]/v[1]),simple_percent_mean=x.mean(),
    minimum=x.min(),maximum=x.max(),min_case=np.unravel_index(x.argmin(),x.shape),max_case=np.unravel_index(x.argmax(),x.shape),
    improved=int((x>0).sum()),pairs=x.size)
 avg=dict(pitch_mm=pitch,views=METRIC_VIEW,BUS=totals(main),BUS_CAM=totals(allw),paths=[d['key'] for d in results],
    method='10 trajectories; 7 matched samples per trajectory, 12 orthographic azimuths at +16 degrees. Sum of the two arm images in isolation, not mutual occlusion. Equal weighting by sample. Visibility computed by z-buffer on wire mesh only, excluding connectors and shadows. CAM physical presence only in second scenario.',
    json_sha256={k:hashlib.sha256((target/(k+'.json')).read_bytes()).hexdigest() for k in loc})
 (target/'result.json').write_text(json.dumps(avg,default=lambda x:x.tolist(),indent=1),'utf8')
 with (target/'pairs.csv').open('w',encoding='utf-8-sig',newline='') as f:
  wr=csv.writer(f)
  wr.writerow('path,phase,t_sec,loaded,az_deg,el_deg,bare_BUS,short_BUS,H_BUS,pct_BUS,bare_all,short_all,H_all,pct_all'.split(','))
  for i,k in enumerate(loc):
   for u in range(7):
    for j,(a,b) in enumerate(METRIC_VIEW):
     s=results[i]['snaps'][u]
     wr.writerow([k,u,s['s'],s['load'],a,b,*[round(v,5) for m in (main[i,u,j],allw[i,u,j]) for v in (*m,100*(1-m[2]/m[1]))]])
 print('BUS',avg['BUS'],'with CAM',avg['BUS_CAM'])
if __name__=='__main__':survey_series(keys=sys.argv[1:])
