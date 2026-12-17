"""Strain/stress recovery and strength screens for remeshed printed structures.
Each linear tetrahedron has average deposited density rho and homogenized E/E0=rho**alpha.
Use the full-density constitutive matrix for a conservative strain-based material screen.
The output is NOT an allowable for real printed parts. Units MPa, N, mm.
"""
from stiffness import *
from scipy.spatial import cKDTree
ALLOW=np.array([20.,8.,5.5]) # in-plane von Mises, through-thickness normal and interlayer shear
def recover(x,t,u,D=None):
 if D is None:D=orthogonal()
 sig=np.zeros((len(t),6));chunk=34000
 for i in range(0,len(t),chunk):
  j=slice(i,i+chunk);part=t[j]
  ds=u[part].reshape(-1,12)
  eps=np.einsum('ijt,it->ij',Bmatrix(x[part]),ds)
  sig[j]=eps@D.T
 return sig
def strengths(sig):
 x,y,z,xy,yz,zx=sig.T
 layer=np.sqrt(x*x-x*z+z*z+3*zx*zx)
 peel=np.abs(y);shear=np.hypot(xy,yz)
 return np.column_stack([layer,peel,shear])
def safety_ratio(material):
 return np.linalg.norm(material/ALLOW,axis=1)
def quant(g,V,p):
 s=np.argsort(g);rel=np.cumsum(V[s]);rel/=rel[-1]
 return np.interp(p,rel,g[s])
def kernel_rank(x,g,V,rad=1.75):
 # moving 1.75 mm material patch to suppress point/constraint singularities.
 # Screen the hottest cells plus local grid maxima until an upper bound is reached.
 tree=cKDTree(x)
 ix=np.argsort(g)[::-1]
 mark=np.ones(len(g),bool);best=-1.;ctr=0
 for k in ix:
  if not mark[k]:continue
  if g[k]<best:break
  sel=tree.query_ball_point(x[k],rad)
  val=np.average(g[sel],weights=V[sel])
  mark[tree.query_ball_point(x[k],rad*.27)]=False
  if val>best:best=val;ctr=k
 return best,ctr
def fields(model,size=1.15,tag=''):
 loc=DIR/(model+'_'+str(float(size)))
 mesh=np.load(str(loc)+'.npz');f=np.load(str(loc)+tag+'_res.npz')
 return mesh['xyz'],mesh['tet'],mesh['vol'],mesh['quality'],f['u'],f['rho'],f['mod']
def assess(model,size,load,tag='',patch=True,details=False):
 x,tet,V,Q,u,rho,m=fields(model,size,tag)
 d=u@A(load)
 sig=recover(x,tet,d)
 material=strengths(sig)
 rc=safety_ratio(material)
 cm=x[tet].mean(axis=1)
 w=V*rho
 imax=np.argmax(rc);p0=cm[imax]
 if patch:gp,j=kernel_rank(cm,rc,w)
 else:gp,j=rc[imax],imax
 qr=quant(rc,w,[.95,.99,.999,.9999])
 res=dict(model=model,mesh=size,tipDispMax=np.max(np.linalg.norm(d,axis=1)),stressMaxPlaneNormalShearMPa=material.max(axis=0),
   worstMaterialMPa=material[imax],maxPoint=p0,worstCellQuality=Q[imax],worstRho=rho[imax],
   rawFactor=1./rc[imax],patchFactor=1./gp,patchPoint=cm[j],quantileFactors=1./qr,overRatio=w[rc>=1.].sum()/w.sum())
 if details:
  strain=sig@np.linalg.inv(orthogonal())
  en=np.sum(strain*sig,axis=1)*m*V*.5
  res.update(energy=en.sum(),hotUtilByX=np.histogram(cm[:,0],bins=np.arange(-70,90,10),weights=en/en.sum())[0])
  return res,(cm,rc,w,en,d)
 return res
def single(a,k,size):
 c=compare(a,'B'+k,size=size,verbose=False)[k]
 for i,m in enumerate(c['parts']):
  s=next(iter(c['cases'].values()))['links'][i]
  v,meta=assess(m,size,s['load'],patch=True,details=True)
  print(m,size,'min',np.round([v['rawFactor'],v['patchFactor'],*v['quantileFactors']],2),'maxMPa',v['stressMaxPlaneNormalShearMPa'].round(1),
        'pos',v['maxPoint'].round(1),v['patchPoint'].round(1),'energy% ',np.round(v['hotUtilByX']*100,1),flush=True)
if __name__=='__main__':
 for a,k in [('F','NK'),('L','RR')]:
  single(a,k,1.15)
