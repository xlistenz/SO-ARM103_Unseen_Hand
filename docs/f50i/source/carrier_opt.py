"""Form finding of the cantilever integrated with the F50 wrist-to-jaw connector.
Q1 bricks, compliance probes normalized by fully dense region, plate layers tied.
Axis order is N,U,V. Anisotropic stiffness is rotated to the true build axis.
"""
from carrier_specs import *
import time,itertools,csv
from cvxopt import matrix,spmatrix,cholmod
from scipy.sparse import coo_matrix,diags
from scipy.spatial import cKDTree
from shapely import contains_xy
from threadpoolctl import threadpool_limits
SIG=np.array(list(itertools.product([-1.,1.],repeat=3)))
def ke(h,mat):
 out=0.
 for xi in SIG/np.sqrt(3.):
  t=(1.+SIG*xi)/2.
  g=SIG*t[:,[1,2,0]]*t[:,[2,0,1]]/h
  B=np.zeros((6,24))
  for i in range(3):
   a=(i+1)%3
   B[i,i::3]=g[:,i]
   B[i+3,i::3]=g[:,a]
   B[i+3,a::3]=g[:,i]
  out+=B.T@mat@B*(np.prod(h)/8.)
 return out
class Carrier:
 def __init__(self,step,thickness,filter_mm,target,handling=False):
  self.target=target;self.filt=filter_mm;self.study='F50I'
  poly,aperture,slots=geometry()
  self.shape=poly
  self.edges=edges=[np.linspace(BACK,FACE,thickness+1),np.linspace(-21.,21.,round(42./step)+1),np.linspace(-34.,21.,round(55./step)+1)]
  self.h=np.array([a[1]-a[0] for a in edges])
  Y,Z=np.meshgrid(*[(a[:-1]+a[1:])/2 for a in edges[1:]],indexing='ij')
  mask=contains_xy(poly,Y,Z)
  # Retain continuous land around slotted holes, screw head recesses and service opening.
  non_design=~contains_xy(poly.buffer(-1.65,quad_segs=8),Y,Z)
  for s in slots:non_design|=contains_xy(s.buffer(3.49),Y,Z)
  non_design|=Z<(-29.0 if step<.76 else -30.86)
  self.mask=mask
  iy,iz=np.where(mask);self.yz=yz=np.c_[Y[mask],Z[mask]]
  self.keep=non_design[mask]
  self.ncol=len(iy);self.thickness=thickness
  cells=np.array([[a,i,k]for i,k in zip(iy,iz)for a in range(thickness)])
  nodes,elem=np.unique((cells[:,None,:]+((SIG+1)/2).astype(int)).reshape(-1,3),axis=0,return_inverse=True)
  pos=np.stack([p[q]for p,q in zip(edges,nodes.T)],axis=1)
  self.nd=pos.size; self.pos=pos
  self.dof=(3*elem.reshape(-1,8,1)+np.arange(3)).reshape(-1,24).astype('int32')
  perm=[2,0,1,5,3,4]
  self.mat=unit_moduli()[perm,:][:,perm]
  self.K=ke(self.h,self.mat)
  t,u,v=pos.T
  fixed=(v<-32.08)
  free=np.repeat(~fixed,3);self.free=free;self.n=int(free.sum())
  faces=[(t>.72)&(np.hypot(u-x,v-y)<3.18)&(np.hypot(u-x,v-y)>1.75)for x,y in screw_centres(28.5)]
  self.loadbase=[faces[0]|faces[1],faces[2]|faces[3]]
  self.names=['normal','side','vertical','twist','pitch','yaw','diagonal_A','diagonal_B','eccentric_pull','port_service']
  self.w=A([.16,.095,.12,.105,.095,.095,.10,.10,.075,.055])
  assert abs(self.w.sum()-1.)<1.e-8
  self.F=np.zeros((self.nd,len(self.names)))
  nd,ud,vd=np.eye(3)
  for j,(fa,(x,y)) in enumerate(zip(faces,screw_centres(2.))):
   assert fa.sum()>3
   forces=[nd/4,ud/4,vd/4,(-y*ud+x*vd)/np.sqrt(2)/4,nd*y/4,nd*x/4,nd*(.5 if j<2 else 0.),nd*(.5 if j>=2 else 0.),(nd-.45*vd)*(.42 if y>0 else .08)]
   for k,f in enumerate(forces):self.F[:,k].reshape(-1,3)[fa]+=f/fa.sum()
  load=(abs(u)<4)&(v>7.52)&(v<9.1)
  self.F[:,-1].reshape(-1,3)[load]=(.65*nd-.35*vd)/load.sum()
  if handling:
   # Edge pressure when handling the camera. Keep a path across
   # the middle of each short side without prescribing the ligament shape.
   self.names+=['push_top','push_bottom','lateral_port_L','lateral_port_R']
   self.w=np.r_[.78*self.w,.064,.064,.046,.046]
   old=self.F
   self.F=np.zeros((self.nd,len(self.names)));self.F[:,:10]=old
   for ii,(m,force)in enumerate([
     ((v>16.42)&(abs(u)<2.80),nd*.31-vd),
     ((v<-11.65)&(v>-13.38)&(abs(u)<2.80),nd*.31+vd),
     ((u<-10.7)&(u>-12.4)&(abs(v+1.3)<2.),.33*nd-ud),
     ((u>10.7)&(u<12.4)&(abs(v+1.3)<2.),.33*nd+ud)]):
    assert m.sum()>1
    self.F[:,10+ii].reshape(-1,3)[m]=force/m.sum()
  codes=np.cumsum(free,dtype='int32')-1; codes[~free]=-1
  ed=codes[self.dof]
  a,b=np.tril_indices(24)
  row=np.maximum(ed[:,a],ed[:,b]);col=np.minimum(ed[:,a],ed[:,b])
  i,g=np.nonzero(col>=0)
  self.e=(i//thickness).astype('i')
  self.kk=self.K[a[g],b[g]]
  key,idx=np.unique(col[i,g].astype('int64')*self.n+row[i,g],return_inverse=True)
  self.idx=idx.ravel().astype('i')
  self.D=spmatrix(1.,(key%self.n).astype(int),(key//self.n).astype(int),(self.n,self.n))
  cholmod.options['supernodal']=2
  self.sym=cholmod.symbolic(self.D)
  i,g=cKDTree(yz).query_pairs(self.filt,output_type='ndarray').T
  weight=np.maximum(0,self.filt-np.linalg.norm(yz[i]-yz[g],axis=1))
  H=coo_matrix((weight,(i,g)),shape=(len(yz),)*2).tocsr()
  H=H+H.T+diags(np.ones(len(yz))*self.filt)
  self.H=diags(1./np.asarray(H.sum(axis=1)).ravel())@H
  self.HT=self.H.T.tocsr()
 def solve(self,rho,p):
  k=.00001+.99999*rho**p
  self.D.V=matrix(np.bincount(self.idx,weights=self.kk*k[self.e]))
  cholmod.numeric(self.D,self.sym)
  vec=matrix(self.F[self.free]);cholmod.solve(self.sym,vec)
  u=np.zeros_like(self.F);u[self.free]=A(vec)
  X=u[self.dof]
  eng=(X*(self.K@X)).sum(1).reshape(self.ncol,self.thickness,-1).sum(1)
  val=(self.F*u).sum(0)
  self.resid=max(getattr(self,'resid',0.),float(np.max(np.abs(k@eng/val-1))))
  assert self.resid<2.e-5 and np.min(val)>0,self.resid
  return val,-p*.99999*rho[:,None]**(p-1)*eng
 def project(self,x,beta):
  a=np.tanh(beta*.5)
  t=np.tanh(beta*(self.H@x-.5))
  rho=(t+a)/2/a
  grad=beta*(1.-t*t)/2/a
  rho[self.keep]=1.;grad[self.keep]=0.
  return rho,grad
 def difference(self):
  rng=np.random.default_rng(291)
  x=rng.uniform(.37,.73,self.ncol);x[self.keep]=1.
  v=rng.normal(size=self.ncol);v[self.keep]=0
  eps=.00004
  den,d=self.project(x,2.)
  m,dh=self.solve(den,2.5)
  an=v@(self.HT@(d[:,None]*dh))
  fd=(self.solve(self.project(x+eps*v,2.)[0],2.5)[0]-self.solve(self.project(x-eps*v,2.)[0],2.5)[0])/(2*eps)
  err=np.max(abs(fd-an)/np.maximum(abs(an),.001*m))
  assert err<.003,err
  return float(err)
 def run(self,ident,iters=110):
  start=time.monotonic()
  d=TMP/'simp'/ident;d.mkdir(parents=True,exist_ok=True)
  print(ident,'elements',len(self.dof),'design',self.ncol,'frozen',self.keep.mean(),'target',self.target,'free dofs',self.n,flush=True)
  assert self.keep.mean()+.075<self.target
  solid=self.solve(np.ones(self.ncol),1.)[0]
  w=self.w/solid
  print('solid',solid,'sec/solve',time.monotonic()-start)
  grad=self.difference()
  print('central difference error',grad)
  x=np.ones(self.ncol)
  x[~self.keep]=(self.target-self.keep.mean())/(1-self.keep.mean())
  initial=x.copy()
  history=[]
  def checkpoint():
   field=np.zeros(self.mask.shape);field[self.mask]=density
   np.savez_compressed(d/'field.npz',density=field,keep=self.keep,mask=self.mask,raw=x,yz=self.yz,
     xx=self.edges[0],yy=self.edges[1],zz=self.edges[2], F=self.F,xyz=self.pos,
     loadTop=self.loadbase[0],loadSeat=self.loadbase[1],fixed=(~self.free).reshape(-1,3)[:,0],D=self.mat)
   with (d/'iterations.csv').open('w',encoding='utf8',newline='')as f:
    wri=csv.writer(f);wri.writerow(['iteration','p','beta','weighted_relative_compliance','volume_fraction','max_change','grey','elapsed_s',*self.names]);wri.writerows(history)
  for i in range(iters):
   p=min(3.,1.25+.065*i)
   b=1 if i<27 else 2 if i<43 else 3.5 if i<61 else 5 if i<78 else 7
   density,dr=self.project(x,b)
   c,dc=self.solve(density,p)
   obj=w@c;df=self.HT@(dr*(dc@w));dv=self.HT@dr
   fac=-df/np.maximum(dv,1e-15)
   amp=.35 if i<30 else .23 if i<67 else .14
   move=.14 if i<35 else .09 if i<70 else .045
   lower=np.maximum(.001,x-move);upper=np.minimum(1,x+move)
   lo=1e-24;hi=25*max(fac)
   for _ in range(42):
    mid=(lo+hi)/2
    xn=np.clip(x*np.maximum(1.e-16,fac/mid)**amp,lower,upper)
    xn[self.keep]=1.
    if self.project(xn,b)[0].mean()>self.target:lo=mid
    else:hi=mid
   step=max(abs(xn-x))
   history.append([i+1,p,b,obj,density.mean(),step,4.*np.mean(density*(1-density)),time.monotonic()-start,*c])
   if i%15==0 or i==iters-1:print(ident,*['%.5g'%v for v in history[-1][:8]],flush=True)
   if i%25==0:checkpoint()
   if i>=90 and step<.005 and max(abs(o[3]/obj-1)for o in history[-10:])<.00035:break
   if i!=iters-1:x=xn
  checkpoint()
  uniform=self.solve(initial,3)[0]
  r=dict(study=ident,units='mm N MPa',model='Q1 3D bricks, N U V coordinates, layers tied through N, printed along +N',
   frozen_fraction=float(self.keep.mean()),filter_mm=self.filt,target=self.target,nhex=len(self.dof),variables=self.ncol-int(self.keep.sum()),freeDOF=self.n,
   thickness_ne=self.thickness,cell_mm=self.h,iterations=i+1,max_energy_error=self.resid,gradient_test=grad,
   E_XY=1300.,E_Z=920.,G_XZ_YZ=325.,assumed_nu=.32,loads=self.names,normalised_weights=self.w,
   solid_compliance=solid,final_compliance=c,weighted_ratio_solid=float(obj),
   density_fraction=float(density.mean()),last_move=float(step),grey_fraction=float(history[-1][6]),
   equal_density_SIMP_penalised_compliance=uniform,design_face_area_mm2=float(self.shape.area),
   scope='Integral F50 extension plane. Lower root section restrained. Compliance probes listed in loads. Nominal unstepped plate only. No strength claim.')
  r['region']=self.study
  save(d/'study.json',r)
  print('DONE',ident,round(time.monotonic()-start,1),'s. ratio',r['weighted_ratio_solid'],'volume',r['density_fraction'],flush=True)
  return r
if __name__=='__main__':
 import gc
 with threadpool_limits(limits=1):
  for a in sys.argv[1:]:
   key,h,n,f,v,it=a.split(':')
   Carrier(float(h),int(n),float(f),float(v),key.startswith('H')).run(key,int(it));gc.collect()
