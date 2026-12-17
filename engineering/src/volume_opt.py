"""UH01 v02: independent 3D density variables, Q1 hex elasticity and compliance minimisation.
Coordinates mm: (longitudinal x, transverse z, print height h) in the aligned link frame.
Full solid ends transfer moments across the fork. The control polygons for the printable
model are derived separately; the density field itself is deliberately not a print file.
"""
import os,sys,json,time,csv
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix,diags
from cvxopt import matrix,spmatrix,cholmod
from threadpoolctl import threadpool_limits
from simp import cases,elastic,hexK,dirs,traction,domain
A=np.asarray
folder=Path('03_analysis/volume')
folder.mkdir(exist_ok=True,parents=True)
# number of design cells along each dimension, density filter radius mm, fraction.
SCHEMES={'A':(29,24,10,4.35,.43),'B':(33,28,12,3.45,.355),
         'C':(34,28,15,3.65,.385),'D':(38,32,17,3.25,.345),'T':(24,20,8,4.25,.41)}
def grid(arm,p,key):
 nx,nz,nh,rad,vf=SCHEMES[key]
 xz=31.7 if p=='upper' else 30.2
 upper=35.4 if key in ('C','D') else 27.6
 a=[np.linspace(x,y,n+1) for x,y,n in [(-25.5,49.8,nx),(-xz,xz,nz),(0.,upper,nh)]]
 c=[(b[1:]+b[:-1])*.5 for b in a]
 X,Z,H=np.meshgrid(*c,indexing='ij')
 ok=domain(p,X,Z)
 # Envelope taper to retain 24 mm tall motor ends at the two interfaces.
 if key in ('C','D'):
  ok&=H<np.interp(X,[-25.5,-16,0,18,30,42,49.8],[24,28,34,35.4,34.7,30.,25.])
 else:ok&=H<np.minimum(27.6,24+np.minimum((X+25.5)*.35,(49.8-X)*.32))
 # One servo channel; the opposite channel carries the optional camera cable.
 # Only a narrow rib directly under the channel is kept solid, not the whole cheek.
 side=-1 if p=='upper' else 1
 eligible=(arm=='F')|(Z*side>0)
 edge=np.clip(31.7+(6.7/28.119)*(X-8.657),25,31.7) if p=='upper' else np.clip(26.+.446*(X-14.15),26.,30.2)
 rail=eligible&(np.abs(H-12)<4.6)&(X>-19.1)&(X<47.)&(abs(Z)>edge-3.0)
 keep=(X<-22.7)|(X>46.6)|rail
 idx=np.column_stack(np.where(ok))
 col=np.stack([b[i] for b,i in zip(c,idx.T)],axis=1)
 nodes,conn=np.unique((idx[:,None,:]+((dirs[None]+1)//2)).reshape(-1,3),axis=0,return_inverse=True)
 xyz=np.column_stack([b[i] for b,i in zip(a,nodes.T)])
 dof=(conn.reshape(-1,8,1)*3+np.arange(3)).reshape(-1,24).astype('int32')
 return (a,xyz,dof,ok,col,keep[ok],rad,vf)
class Problem:
 def __init__(self,arm,p,key):
  self.arm,self.link,self.key=arm,p,key
  self.edges,self.xyz,self.dof,self.mask,self.col,self.locked,self.rad,self.vf=grid(arm,p,key)
  self.h=A([a[1]-a[0] for a in self.edges])
  self.K=hexK(self.h,elastic())
  self.C=cases(arm,p)
  self.weight=A([b[0] for b in self.C.values()])
  xyz=self.xyz
  self.nel=len(self.col)
  self.free=np.repeat(xyz[:,0]<self.edges[0][-1],3)
  self.n=int(self.free.sum())
  self.F=np.zeros((xyz.size,len(self.C)))
  load=xyz[:,0]==self.edges[0][0]
  self.F[np.repeat(load,3)]=traction(xyz,load)@A([t[1] for t in self.C.values()]).T
  self.Ff=self.F[self.free]
  # The DOF at the right-hand end has fixed displacement. Only a lower triangle is assembled.
  ik=np.cumsum(self.free,dtype='int32')-1;ik[~self.free]=-1
  ed=ik[self.dof]
  a,b=np.tril_indices(24)
  u,v=ed[:,a],ed[:,b]
  row=np.maximum(u,v);col=np.minimum(u,v)
  good=col>=0
  e,k=np.nonzero(good)
  self.kk=self.K[a[k],b[k]]
  self.e=e.astype('int32')
  loc,scatter=np.unique(col[good]*np.int64(self.n)+row[good],return_inverse=True)
  self.scatter=scatter.astype('int32')
  self.D=spmatrix(1.,np.asarray(loc%self.n,dtype='int32'),np.asarray(loc//self.n,dtype='int32'),(self.n,self.n))
  cholmod.options['supernodal']=2
  self.sym=cholmod.symbolic(self.D)
  i,j=cKDTree(self.col).query_pairs(self.rad,output_type='ndarray').T
  w=np.maximum(0,self.rad-np.linalg.norm(self.col[i]-self.col[j],axis=1))
  B=coo_matrix((w,(i,j)),shape=(self.nel,)*2).tocsr()
  H=B+B.T+diags(np.ones(self.nel)*self.rad)
  self.H=diags(1/np.asarray(H.sum(axis=1)).reshape(-1))@H
  self.HT=self.H.T.tocsr()
  self.energy_error=0.
 def solve(self,x,p):
  eps=1.e-5
  k=eps+(1.-eps)*x**p
  self.D.V=matrix(np.bincount(self.scatter,weights=self.kk*k[self.e]))
  cholmod.numeric(self.D,self.sym)
  u=matrix(self.Ff);cholmod.solve(self.sym,u)
  U=np.zeros_like(self.F);U[self.free]=np.asarray(u)
  loc=U[self.dof]
  en=(loc*(self.K@loc)).sum(axis=1)
  J=(self.F*U).sum(axis=0)
  err=float(np.max(np.abs((k@en)/J-1)))
  self.energy_error=max(err,self.energy_error)
  assert err<2.e-6 and min(J)>0,err
  return J,-p*(1-eps)*x[:,None]**(p-1)*en
 def physical(self,x,beta):
  a=np.tanh(.5*beta)
  z=np.tanh(beta*(self.H@x-.5))
  b=(a+z)/(2*a);b[self.locked]=1.
  d=beta*(1.-z*z)/(2*a);d[self.locked]=0.
  return b,d
 def check(self,ref):
  rng=np.random.default_rng(102)
  xx=rng.uniform(.23,.72,size=self.nel);xx[self.locked]=1.
  dr=rng.normal(size=(3,self.nel));dr[:,self.locked]=0.
  beta=2.5;p=2.9
  x,grad=self.physical(xx,beta);J,dc=self.solve(x,p)
  ana=dr@(self.HT@(grad[:,None]*dc))
  fd=[]
  for v in dr:
   def plus(a):return self.solve(self.physical(xx+a*v,beta)[0],p)[0]
   fd.append((plus(.000025)-plus(-.000025))/.00005)
  rel=np.max(abs(A(fd)-ana)/np.maximum(abs(ana),.001*ref))
  print('FD gradient max',rel,flush=True);assert rel<.001
  return dict(seed=102,delta=.000025,analytic=ana.tolist(),fd=A(fd).tolist(),maxrel=float(rel),floor='0.001*solid')
 def run(self,iters=170):
  tic=time.monotonic()
  base='%s_%s_%s'%(self.arm,self.link,self.key)
  f=folder/base
  print(base,self.nel,'free DOF',self.n,'frozen',self.locked.mean(),flush=True)
  assert self.locked.mean()+.08<self.vf
  x=np.ones(self.nel)
  ref,_=self.solve(x,1.)
  print(base,'unit solid',ref,'s',round(time.monotonic()-tic,3),flush=True)
  w=self.weight/ref
  chk=self.check(ref)
  x[~self.locked]=(self.vf-self.locked.mean())/(1-self.locked.mean())
  history=[];reason='iteration limit'
  def checkpoint():
   rho=np.zeros(self.mask.shape);rho[self.mask]=b
   np.savez_compressed(f.with_suffix('.npz'),rho=rho,mask=self.mask,locked=self.locked,x=x,coords=self.col,
          xyz=self.xyz,dofs=self.dof,xedge=self.edges[0],zedge=self.edges[1],hedge=self.edges[2],loads=self.F)
   with f.with_suffix('.csv').open('w',newline='') as file:
    wr=csv.writer(file);wr.writerow(['iteration','penalty','beta','normalised_J','volume_fraction','move','grey','elapsed_s',*self.C]);wr.writerows(history)
   value=dict(name=base,material=dict(E=1300.,nu=.35),coordinates=['x','z','h'],mm=self.h.tolist(),filter_mm=self.rad,
        free_dofs=self.n,hexes=self.nel,target=self.vf,vol=float(b.mean()),protected=int(self.locked.sum()),independent=int((~self.locked).sum()),
        solid_volume_grid_mm3=float(self.nel*np.prod(self.h)),cases=self.C,solid_J=ref.tolist(),J=comp.tolist(),weighted_normalized_J=float(obj),
        grey=history[-1][6],steps=len(history),move=float(change),end_reason=reason,energy_relative_error=self.energy_error,
        finite_difference=chk,max_density_range_along_h=float(np.max(np.ptp(rho,axis=2)[np.all(self.mask,axis=2)])),
        noted='Linear-elastic design envelope only. End frames, ducts, hardware and sliced anisotropic solids are verified separately.')
   f.with_suffix('.json').write_text(json.dumps(value,indent=2),encoding='utf8')
  for it in range(iters):
   p=min(3.,1.35+.0625*it);beta=1. if it<27 else 2. if it<43 else 3.4 if it<62 else 5.
   b,d=self.physical(x,beta);comp,dc=self.solve(b,p)
   obj=comp@w
   df=self.HT@(d*(dc@w));dv=self.HT@d
   fac=-df/np.maximum(dv,1.e-14)
   amp=.37 if it<37 else .245 if it<76 else .164 if it<120 else .12
   move=.14 if it<37 else .09 if it<70 else .055 if it<115 else .036
   lower=np.maximum(.001,x-move);upper=np.minimum(1.,x+move)
   lo=1e-24;hi=50*max(fac)
   # Projection is nonlinear; use the physical volume after filtering and clamping.
   for _ in range(42):
    mid=(lo+hi)/2
    nxt=np.clip(x*np.maximum(1.e-16,fac/mid)**amp,lower,upper)
    nxt[self.locked]=1.
    if self.physical(nxt,beta)[0].mean()>self.vf:lo=mid
    else:hi=mid
   change=np.max(abs(x-nxt))
   history.append([it+1,p,beta,obj,b.mean(),change,float(4*np.mean(b*(1-b))),time.monotonic()-tic,*comp])
   if it%10==0 or it==iters-1:print(base,*['%.6g'%v for v in history[-1][:8]],flush=True)
   if it>=80 and max(abs(o[3]/obj-1) for o in history[-9:])<.00045 and change<.015 and abs(b.mean()-self.vf)<1e-5:
    reason='9-iterate weighted objective span under 0.045%, max design increment under 0.015';break
   if (it+1)%35==0:checkpoint()
   if it+1<iters:x=nxt
  checkpoint()
  print('END',base,len(history),reason,flush=True)
if __name__=='__main__':
 import gc
 with threadpool_limits(limits=1):
  for arg in sys.argv[1:]:
   s=arg.split(':')
   Problem(*s[:3]).run(int(s[3]) if len(s)>3 else 200);gc.collect()
