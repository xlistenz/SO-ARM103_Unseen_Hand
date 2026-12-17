"""Quasi-static stress envelope over every time sample of the nominal task.
The load vectors include link gravity, the object and for L the balancing hand.
The pose, not the stress, is sampled. No servo stiffness or acceleration is assumed.
No thresholding of stress on the figure changes the numerical values.
"""
import numpy as np, time, os, sys
from pathlib import Path
import response as re
import stress as st
from lowdesk import pair
from stiffness import cases,anchor,loads
from trial import history, testset
from dyn import batch
from fea import save_json,text_json
from threadpoolctl import threadpool_limits
A=Path('03_analysis');D=A/'motion_stress'
D.mkdir(exist_ok=True,parents=True)
def sequences(arm,hz=100):
 ma=anchor(arm);out={}
 for tr in [pair()[0],*testset()]:
  h=history(tr,hz)
  if arm=='F':
   hp=h;hand=None
  else:
   hp=dict(h,q=h['leader'],nodes=batch(h['leader']))
   hand=re.equilibrium(hp['nodes'],ma)
   assert np.max(np.abs(hand['residual']))<1.e-5
  L,v=re.linkcombine(arm,hp,ma,hand)
  out[tr.name]=(L,h['t'],hp['q'],np.linalg.norm(v,axis=1),h['on'])
 return out
def palm():
 ma=anchor('L')
 records=[]
 for tag in ['trigger','teach_down']:
  q,obj,e,acc,fx,tx=cases('L')[tag]
  ns=batch(np.array([q]))
  hand=re.equilibrium(ns,ma);f=hand['force'][0];m=hand['moment'][0]*1000.
  states=[('free',f*0,m*0),('balance',f,m),('unbalanced_force',fx,tx)]
  if tag=='trigger':
   states.extend([('balanced_couple',f,m+tx),('balanced_pull',f+fx,m+tx)])
   states.extend([('balance_plus_%dN'%d,f+np.array(fx)*(d/5),m+np.array(tx)*(d/5)) for d in [1,2,3,4]])
  for name,force,moment in states:
   sc=(q,obj,e,acc,force,moment)
   record=dict(pose=tag,case=name,q=q,force_N=force,moment_Nmm=moment,uniform_hand_balance_N=f,uniform_hand_balance_Nmm=m,links={})
   total=np.zeros(3)
   for k in ['upper','fore']:
    model='L_'+k+'_R2';info=text_json(A/'fea'/(model+'_1.15_print.json'))
    state=loads('L',k,ma,info,sc)
    record['links'][k]=state['load'];total+=state['delta']
   record['delta']=total;record['mm']=np.linalg.norm(total)
   records.append(record)
 return records
def basis(model,sz):
 x,t,V,Q,u,rho,m=st.fields(model,sz,'_print')
 assert u.shape[2]==9
 # Construct in chunks to avoid one 12 x 6 x 9 block per element.
 D0=st.orthogonal();I=np.eye(6)
 # equivalent in-plane stress squared = (X-.5 Z)^2 + .75 Z^2 + 3 ZX^2
 norm=np.stack([(I[0]-.5*I[2])/20.,I[2]*np.sqrt(.75)/20.,I[5]*np.sqrt(3.)/20.,I[1]/8.,I[3]/5.5,I[4]/5.5])
 material=norm@D0
 K=np.empty((len(t),6,9))
 for j in range(0,len(t),7000):
  s=slice(j,j+7000)
  a=t[s]
  B=st.Bmatrix(x[a])
  eps=np.einsum('swk,skt->swt',B,u[a].reshape(-1,12,9),optimize=True)
  K[s]=material@eps
 return x[t].mean(axis=1),V*rho,K
def metrics(cm,weight,K,w,track,kind):
 # Orthonormal basis in load-coordinate space. If w=C U^T, then
 # ||K_i w_t||_2 <= sum_j max_s|C_sj| ||K_i U_j||_2. Only discard
 # cells with this upper bound below the best value already seen.
 _,_,Ut=np.linalg.svd(w,full_matrices=False)
 c=np.max(np.abs(w@Ut.T),axis=0)
 upper=np.empty(len(K))
 for j in range(0,len(K),20000):
  s=slice(j,j+20000)
  upper[s]=np.linalg.norm(K[s]@Ut.T,axis=1)@c
 rank=np.argsort(-upper);best=-1.;cursor=0
 # Use all frames in each retained element. Arithmetic in FP64.
 while cursor<len(K) and upper[rank[cursor]]>=best*(1.-1e-10):
  pick=rank[cursor:cursor+96]
  block=K[pick].reshape(-1,9)@w.T
  vals=np.einsum('mjk,mjk->mk',block.reshape(-1,6,len(w)),block.reshape(-1,6,len(w)))
  r,j=np.unravel_index(np.argmax(vals),vals.shape)
  high=np.sqrt(vals[r,j])
  if high>best:best=high;idx=pick[r];peak=j
  cursor+=len(pick)
 raw=np.linalg.norm(K@w[peak],axis=1)
 assert abs(raw.max()-best)<1.e-8 and np.max(raw-upper)<1.e-7
 node=cm[idx];patch=np.flatnonzero(np.sum((cm-node)**2,axis=1)<=1.75**2)
 local=np.average(raw[patch],weights=weight[patch])
 # direct standard stress recovery for an independent comparison
 if kind=='flat_160':
  z=st.assess(track[0],track[1],w[peak],tag='_print',patch=False)
  assert abs(best*z['rawFactor']-1.)<1.e-7
 return dict(count=len(w),retained=cursor,elements=len(K),cell=int(idx),minimum_factor=float(1./best),max_utilization=best,
  local_at_peak_factor=1./local,local_at_peak_point=node,max_frame=int(peak),largest_unused_bound=upper[rank[cursor]] if cursor<len(K) else 0.,
  over_mass_fraction_peak=weight[raw>1].sum()/weight.sum(),risk_tolerance=1.e-10)
def evaluate(arm,sz,short=False):
 seq=sequences(arm);samples=palm() if arm=='L' else []
 if short:seq={'flat_160':seq['flat_160']}
 for i,k in enumerate(['upper','fore']):
  name=arm+'_'+k+'_R2'
  tic=time.monotonic();cx,dV,K=basis(name,sz)
  records={}
  for label,(p,t,q,disp,carry) in seq.items():
   assert p[i]['model']==name
   out=metrics(cx,dV,K,p[i]['wrench'],(name,sz),label)
   at=out['max_frame']
   out.update(peak_time_s=t[at],peak_angles=q[at],peak_loaded=bool(carry[at]),max_combined_fine_deflection_mm=float(np.max(disp)),peak_load=p[i]['wrench'][at])
   records[label]=out
   print(name,sz,label,round(out['minimum_factor'],3),out['retained'],round(time.monotonic()-tic,2),flush=True)
  # Additional fixed-pose comparisons with the external forces separated.
  back=[]
  for sample in samples:
   w=sample['links'][k];r=np.linalg.norm(K@w,axis=1)
   back.append(dict(sample,cell=int(r.argmax()),minimum_factor=1./r.max(),point=cx[r.argmax()]))
  del K
  export=dict(hz=100,model=name,mesh_mm=sz,cases=records,palm=back,
   scope='Gravity, payload and equilibrium palm only, no dynamics/servo compliance. Worst recovered element over all frames. Local material factor = inverse of weighted mean at 1.75 mm around that element in same frame, not independently maximised. Sag uses 1.15 mm matrix. SVD is not truncated. Full material MPa screening values 20 / 8 / 5.5. Secondary artificial forces in world coordinates.')
  save_json(D/(name+'_'+str(sz)+('_check' if short else '')+'.json'),export)
if __name__=='__main__':
 with threadpool_limits(limits=1):
  for name in sys.argv[1]:
   evaluate(name,float(sys.argv[2]),'test' in sys.argv)
