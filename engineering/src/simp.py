"""3-D hexahedral compliance minimisation with print-through columns.
Coordinates (x, z, h) of a link, h points away from build plate. Units N/mm/MPa.
No design variables in the actuator bays or at either end fitting. No FEA package
is required for the optimisation; the separate tetrahedral verification uses gmsh.
"""
from pathlib import Path
import json,os,time,sys,itertools,csv
import numpy as np
from scipy.sparse import coo_matrix,csr_matrix,diags
from scipy.spatial import cKDTree
from scipy.sparse.linalg import splu
from scipy.ndimage import distance_transform_edt
from threadpoolctl import threadpool_limits
A=np.asarray
FOLDER=Path('03_analysis/simp')
FOLDER.mkdir(parents=True,exist_ok=True)
def domain(name,x,z):
 z=np.abs(z)
 if name=='upper':
  out=np.clip(31.7+(6.7/28.119)*(x-8.657),25.,31.7);a=-19.085
 else:
  out=np.clip(26.+.446*(x-14.15),26.,30.2);a=-10.85
 # fork relief radii at either end. No material in the actuator keep-outs.
 left=np.where(x<a,8.,np.sqrt(np.maximum(0,8**2-(x-a)**2)))
 right=np.where(x>19.75,np.minimum(16.70,7.31+.442*(x-19.75)),np.sqrt(np.maximum(0,8**2-(x-23.)**2)))
 return (z<out)&(z>=np.maximum(left,right))
def elastic(E=1300.,nu=.35):
 la=E*nu/((1+nu)*(1-2*nu));mu=E/(2*(1+nu))
 d=np.diag([2*mu]*3+[mu]*3);d[:3,:3]+=la
 return d
dirs=A(list(itertools.product([-1,1],repeat=3)))
def hexK(h,D):
 # 2 x 2 x 2 Gauss integration of iso-parametric Q1 solid elements
 k=np.zeros((24,24))
 for r in dirs/np.sqrt(3):
  SH=(1+dirs*r)/2
  g=(SH[:,[1,2,0]]*SH[:,[2,0,1]])*dirs/h
  b=np.zeros((6,24))
  for j in range(3):
   b[j,j::3]=g[:,j]
   a=(j+1)%3
   b[j+3,j::3]=g[:,a];b[j+3,a::3]=g[:,j]
  k+=(b.T@D@b)*(np.prod(h)/8)
 return k
def grid(name,step=2.,height=28.,nh=3):
 # symmetric around z=0, grid coordinates at boundaries
 nx=round(76./step);nz=round(32./step)*2
 xs,zs,hs=np.linspace(-26.,50.,nx+1),np.linspace(-32.,32.,nz+1),np.linspace(0.,height,nh+1)
 axes=[xs,zs,hs]
 x,z=np.meshgrid((xs[:-1]+xs[1:])*.5,(zs[:-1]+zs[1:])*.5,indexing='ij')
 inside=domain(name,x,z)
 I,K=np.where(inside);col=np.stack((x[inside],z[inside]),axis=-1)
 elem=np.stack((np.repeat(I,nh),np.repeat(K,nh),np.tile(np.arange(nh),len(I))),axis=1)
 nodes=(elem[:,None,:]+(dirs[None,:,:]+1)//2)
 coord,conn=np.unique(nodes.reshape(-1,3),axis=0,return_inverse=True)
 xyz=np.stack([a[c] for a,c in zip(axes,coord.T)],axis=-1)
 dofs=conn.reshape((-1,8,1))*3+np.arange(3)[None,None]
 # side skins next to both routing zones, x end rings; no artificial skin at symmetry plane
 d=distance_transform_edt(np.pad(inside,1,constant_values=False),sampling=[76/nx,64/nz])[1:-1,1:-1][inside]
 protect=(d<=2.65+step*.45)|(col[:,0]<-22.)|(col[:,0]>46.)
 mirrored=cKDTree(col).query(col*[1,-1])[1]
 assert np.max(np.linalg.norm(col*[1,-1]-col[mirrored],axis=1))<1e-5
 return (xs,zs,hs),inside,col,protect,mirrored,xyz,dofs.reshape((-1,24)).astype(np.int32)
def cases(arm,name):
 # section resultants [Fx,Fz,Fh,Mx,Mz,Mh], force and moment about centroid of input section
 u=(name=='upper')
 if arm=='F':
  return {
   'reach100':(.32,[0,0,-5.7 if u else -4.0,0,-1250 if u else -510,0]),
   'pickup':(.23,[4 if u else 1,0,-2.9 if u else -3.9,42,-560 if u else -160,0]),
   'wrist_offset':(.15,[.4,.25,-3.2,170,-440 if u else -180,25]),
   'yaw_stop':(.15,[0,1.5,-.8,60,-170,330 if u else 170]),
   'elbow_in':(.15,[-4.5,0,1.9,0,220,0])}
 return {
  'teach':(.34,[1,0,-9,0,-1650 if u else -800,0]),
  'move_side':(.18,[1,4,.5,150,-180,810 if u else 400]),
  'trigger':(.17,[5,0,2,155,250,0]),
  'return':(.17,[-5,0,1.8,0,320,0]),
  'tool_roll':(.14,[0,1,0,250,0,0])}
def traction(xyz,mask):
 r=xyz[mask]-xyz[mask].mean(axis=0)
 B=np.zeros((6,3*len(r)))
 B[:3,:]=np.tile(np.eye(3),len(r))
 for j in range(3):B[3:,j::3]=np.cross(r,np.eye(3)[j]).T
 return B.T@np.linalg.inv(B@B.T)
class Design:
 def __init__(self,arm,link,step=2.,nh=3,ht=28.,rad=4.6):
  self.arm=arm;self.link=link;self.step=step;self.ht=ht;self.nh=nh;self.rad=rad
  axes,self.inside,self.col,self.protect,self.mirror,self.xyz,self.edof=grid(link,step,ht,nh)
  self.ax=axes
  size=A([np.diff(a)[0] for a in axes]);self.K0=hexK(size,elastic())
  xyz=self.xyz;self.nd=xyz.size
  self.fixed=np.repeat(xyz[:,0]==50.,3)
  self.free=np.flatnonzero(~self.fixed)
  # pre-evaluate sparse matrix scatter, retaining the free-free block
  g=np.cumsum(~self.fixed,dtype=np.int32)-1;g[self.fixed]=-1
  ix=g[self.edof]
  rr=np.broadcast_to(ix[:,:,None],(len(ix),24,24)).ravel()
  cc=np.broadcast_to(ix[:,None,:],(len(ix),24,24)).ravel()
  good=(rr>=0)&(cc>=0)
  self.good=np.flatnonzero(good)
  dof=len(self.free);self.n=dof
  loc,scatter=np.unique((rr[good].astype('int64')*dof+cc[good]),return_inverse=True)
  self.scatter=scatter
  self.row=(loc//dof).astype(np.int32);self.column=(loc%dof).astype(np.int32)
  self.indptr=np.r_[0,np.cumsum(np.bincount(self.row,minlength=dof))].astype(np.int32)
  self.cases=cases(arm,link)
  self.weights=A([t[0] for t in self.cases.values()])
  self.F=np.zeros((self.nd,len(self.cases)))
  load=xyz[:,0]==-26
  self.F[np.repeat(load,3)]=traction(xyz,load)@A([t[1] for t in self.cases.values()]).T
  kd=cKDTree(self.col);i,j=kd.query_pairs(rad,output_type='ndarray').T
  radii=np.maximum(0,rad-np.linalg.norm(self.col[i]-self.col[j],axis=-1))
  f=coo_matrix((radii,(i,j)),shape=(len(self.col),len(self.col))).tocsr()
  H=f+f.T+diags(np.ones(len(self.col))*rad)
  self.H=diags(1/np.asarray(H.sum(axis=1)).ravel())@H
  self.perm=None
 def solve(self,density,p):
  rho=np.repeat(density,self.nh)
  k=(rho**p*(1-1e-5)+1e-5)
  raw=np.multiply.outer(k,self.K0).ravel()[self.good]
  vals=np.bincount(self.scatter,weights=raw)
  mat=csr_matrix((vals,self.column,self.indptr),shape=(self.n,self.n))
  u=np.zeros_like(self.F)
  if self.perm is None:
   solver=splu(mat.tocsc(),permc_spec='COLAMD',diag_pivot_thresh=0,options={'SymmetricMode':True})
   self.perm=np.argsort(solver.perm_c)
   u[self.free]=solver.solve(self.F[self.free])
  else:
   ix=self.perm
   solver=splu(mat[ix,:][:,ix].tocsc(),permc_spec='NATURAL',diag_pivot_thresh=0,options={'SymmetricMode':True})
   u[self.free[ix]]=solver.solve(self.F[self.free[ix]])
  uu=u[self.edof]
  energy=(uu*(self.K0@uu)).sum(axis=1)
  compliance=(self.F*u).sum(axis=0)
  assert np.allclose(compliance,k@energy,rtol=1e-6)
  dc=-p*(1-1e-5)*density[:,None]**(p-1)*energy.reshape(-1,self.nh,len(self.cases)).sum(axis=1)
  return compliance,dc
 def write(self,key,x,rho,baseline,comp,history,reason):
  path=FOLDER/(self.arm+'_'+self.link+'_'+key)
  z=np.zeros(self.inside.shape);z[self.inside]=rho
  np.savez_compressed(str(path)+'.npz',rho=z,mask=self.inside,x=x,protected=self.protect,cols=self.col,xyz=self.xyz,dofs=self.edof,xedge=self.ax[0],zedge=self.ax[1],hedge=self.ax[2],loads=self.F)
  with open(str(path)+'.csv','w',newline='') as f:
   w=csv.writer(f);w.writerow(['iteration','penalty','projection','objective','volume_share','update_max','grey','elapsed_s',*list(self.cases)])
   w.writerows(history)
  details=dict(arm=self.arm,link=self.link,scheme=key,filter_mm=self.rad,mesh_mm=[a[1]-a[0] for a in self.ax],dofs=self.nd,nhex=len(self.edof),mat=[1300.,.35],loads=self.cases,j0=baseline.tolist(),j=comp.tolist(),iterations=len(history),frozen=float(self.protect.mean()),vol=float(rho.mean()),stop=reason)
  Path(str(path)+'.json').write_text(json.dumps(details,indent=2))
 def opt(self,key,target,iters=100,resume=None):
  locked=self.protect;free=~locked;n=len(locked)
  assert target>np.mean(locked)+.04
  x=np.full(n,(target-locked.mean())/free.mean());x[locked]=1
  ref,_=self.solve(np.ones(n),1.)
  w=self.weights/ref
  t0=time.time();history=[];reason='limit'
  print(f'{self.arm} {self.link} {key} {n} columns {self.nd} dofs {locked.mean():.3f} frozen',flush=True)
  if resume is not None:
   with np.load(resume.with_suffix('.npz')) as archive:
    assert np.array_equal(archive['cols'],self.col) and np.array_equal(archive['loads'],self.F)
    x=archive['x'].copy()
   last=np.genfromtxt(resume.with_suffix('.csv'),delimiter=',',skip_header=1)
   history=last[:-1].tolist()
   assert abs(last[-1,4]-target)<1.e-8 and len(last)<iters
   t0-=history[-1][7]
  for it in range(len(history),iters):
   p=min(3.,1.45+it*.0667)
   beta=1. if it<24 else 2. if it<40 else 3.5 if it<57 else 5.
   s=np.tanh(.5*beta)
   def phys(x):
    z=np.tanh(beta*(self.H@x-.5))
    rho=(s+z)/(2*s);rho[locked]=1.
    grad=beta*(1.-z*z)/(2*s);grad[locked]=0.
    return rho,grad
   rho,grad=phys(x)
   comp,dc=self.solve(rho,p)
   obj=comp@w
   df=self.H.T@(grad*(dc@w));dv=self.H.T@grad
   fac=-.5*(df+df[self.mirror])/np.maximum(dv,1e-16)
   move=.16 if it<40 else .085 if it<75 else .045
   lo,hi=.0,max(fac)*50
   for _ in range(47):
    ll=.5*(lo+hi)
    damp=.36 if it<50 else .215 if it<85 else .14
    new=np.clip(x*(np.maximum(fac/ll,1e-6)**damp),np.maximum(.001,x-move),np.minimum(1.,x+move))
    new[locked]=1
    if phys(new)[0].mean()>target:lo=ll
    else:hi=ll
   change=float(abs(new-x).max())
   history.append([it+1,p,beta,obj,rho.mean(),change,4*np.mean(rho*(1-rho)),time.time()-t0,*comp])
   if resume is not None and it+1==len(last):
    np.testing.assert_allclose(history[-1][:7],last[-1,:7],rtol=1.e-7,atol=1.e-9)
   if it%10==0 or it==iters-1:print(' '.join('%g'%round(e,6) for e in history[-1][:8]),flush=True)
   if it>=70 and max(abs(z[3]/obj-1) for z in history[-9:])<.00045 and change<.015:
    reason='relative compliance span <0.00045 and max update <0.015';break
   if it<iters-1:x=new
  self.write(key,x,rho,ref,comp,history,reason)
if __name__=='__main__':
 arm,link=sys.argv[1:3]
 kw=dict(zip(['step','nh','ht','rad'],map(float,sys.argv[3:7])))
 if 'nh' in kw:kw['nh']=int(kw['nh'])
 with threadpool_limits(limits=1):
  s=Design(arm,link,**kw)
  if len(sys.argv)>7:
   for token in sys.argv[7:]:
    key,target,it=token.split(',');s.opt(key,float(target),int(it))
  else:
   for key,target in [('C',.57),('D',.68)]:s.opt(key,target)
