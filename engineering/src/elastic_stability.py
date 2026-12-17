"""Initial-stress eigenvalue stability screen of the support-constrained remeshed links.
Geometric stiffness is integrated over the first-order tetrahedra, using their equilibrium
Cauchy stress, not the full-filament stress used in the constituent strain check.
K u = lambda (-Kg)u. Both rigid-joint constraints and the passive rotation are retained.
Positive linear bifurcation multipliers are not usable load or fatigue ratings.
"""
from stress import *
from scipy.sparse.linalg import LinearOperator,eigsh
from cvxopt import cholmod,matrix,spmatrix
DIR2=D3/'stability';DIR2.mkdir(exist_ok=True)
def geo(x,t,stress,wt):
 L=sp.csr_matrix((len(x),len(x)))
 for first in range(0,len(t),55000):
  sel=slice(first,first+55000)
  s=stress[sel];f=t[sel];v=x[f]
  S=s[:,[0,3,5,3,1,4,5,4,2]].reshape(-1,3,3)
  d=v[:,1:,:]-v[:,:1,:]
  grad=np.linalg.inv(d).transpose(0,2,1)
  g=np.concatenate([-grad.sum(axis=1,keepdims=True),grad],axis=1)
  q=(g@S@g.transpose(0,2,1))*wt[sel,None,None]
  I=np.repeat(f,4,axis=1).ravel();J=np.tile(f,(1,4)).ravel()
  L+=sp.coo_matrix((q.ravel(),(I,J)),shape=L.shape).tocsr()
 assert np.max(np.abs(L@np.ones(len(x))))<.0001
 return sp.kron(L,sp.eye(3),format='csr')
def factor(k):
 v=sp.tril(k).tocoo();u=spmatrix(v.data,v.row,v.col,k.shape);del v
 cholmod.options['supernodal']=2
 w=cholmod.symbolic(u);cholmod.numeric(u,w)
 def solve(z):
  r=matrix(z);cholmod.solve(w,r)
  return np.array(r).reshape(z.shape)
 return LinearOperator(k.shape,matvec=solve,dtype='float64')
def assess_model(model,size,exhaustive):
 a,p,s=model.split('_')
 study=text_json(D3/('link_response_'+a+'.json'))['reference' if s=='T' else 'sliced'][str(float(size))]
 index=study['parts'].index(model)
 assert index==int(p=='fore')
 tag='' if s=='T' else '_print'
 stamp=model+'_'+str(float(size))
 dest=DIR2/(stamp+'.json')
 report={}
 if dest.exists() and dest.stat().st_mtime>max((DIR/(stamp+tag+'_res.npz')).stat().st_mtime,Path(__file__).stat().st_mtime,(D3/('link_response_'+a+'.json')).stat().st_mtime):
  report=text_json(dest)
 logs=study['cases']
 if not exhaustive:
  q=text_json(DIR2/(model+'_3.0.json'))
  worst=min(q,key=lambda k:q[k]['factor'])
  logs={k:t for k,t in logs.items() if k in [worst,'straight_100' if a=='F' else 'teach_down','pickup_100' if a=='F' else 'trigger']}
 if all(k in report for k in logs):return
 tic=time.time();x,t,V,Q,u,rho,m=fields(model,size,tag)
 C,aux=constraints(x,p)
 K=ksolid(x,t,m,V,orthogonal())
 K=(C.T@K@C).tocsr()
 weight=sp.diags(1./np.sqrt(K.diagonal()))
 K=(weight@K@weight).tocsr();C=C@weight
 invk=factor(K)
 print('factored',model,size,len(x),K.shape,round(time.time()-tic,2),flush=True)
 for name,case in logs.items():
  if name in report:continue
  load=case['links'][index]['load']
  d=u@A(load)
  stress=recover(x,t,d)
  kg=geo(x,t,stress,V*m);B=-(C.T@kg@C).tocsr();del kg
  x0=np.random.default_rng(42).normal(size=K.shape[0])
  v,z=eigsh(B,k=2,M=K,which='LA',Minv=invk,tol=1.e-6,ncv=13,maxiter=280,v0=x0)
  v=v[::-1];z=z[:,::-1];kz=K@z;gz=B@z
  residual=np.linalg.norm(gz-kz*v[None,:],axis=0)/np.linalg.norm(gz,axis=0)
  assert v[0]>0 and residual[0]<.0002,residual
  z0=(C@z[:,0]).reshape(-1,3);length=np.linalg.norm(z0,axis=1);peak=length.argmax()
  mode=z0/length[peak]
  np.savez_compressed(DIR/(stamp+'_'+name+'_mode.npz'),mode=mode.astype('float32'))
  rec=dict(model=model,mesh=size,case=name,force=load,degrees=K.shape[0],elements=len(t),factor=1/v[0],second=1/v[1],residual=residual,mode_peak=x[peak],shape_axis=mode[peak])
  report[name]=rec;save_json(dest,report)
  print(model,size,name,np.round(1./v,3),'resid %.3g'%residual[0],np.round(x[peak],2),'s',round(time.time()-tic,1),flush=True)
  del B,gz,kz,z;gc.collect()
def tableout():
 rows=[]
 for path in sorted(DIR2.glob('*.json')):
  for r in text_json(path).values():rows.append([r['model'],r['mesh'],r['case'],r['degrees'],r['elements'],r['factor'],r['second'],r['residual'][0],*r['mode_peak']])
 with open(D3/'elastic_stability.csv','w',encoding='utf-8-sig',newline='') as f:
  m=csv.writer(f);m.writerow('model,mesh_mm,load,free_dofs,tetrahedra,linear_multiplier_1,linear_multiplier_2,relative_residual,mode_peak_x,mode_peak_y,mode_peak_z'.split(','));m.writerows(rows)
if __name__=='__main__':
 for s in sys.argv[1:]:
  if s=='table':tableout();continue
  settings=s.split(',')
  for name in settings[1:] if len(settings)>1 else ['F_upper_R2','F_fore_R2','L_upper_R2','L_fore_R2','F_upper_T','F_fore_T','L_upper_T','L_fore_T']:
   size=float(settings[0].rstrip('*'));assess_model(name,size,size==3. or '*' in settings[0]);gc.collect()
  tableout()
