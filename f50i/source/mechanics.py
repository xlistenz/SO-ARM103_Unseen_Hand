"""Linear small-strain screening, independent tetrahedra on the exported solids.
Not a prediction of printed fatigue, retention force or the servo case stiffness.
Units N mm MPa. For local UVN coordinates, material #3 is layer-normal.
"""
from design import *
import time,gc
from cvxopt import matrix,spmatrix,cholmod
import scipy.sparse as sp
from threadpoolctl import threadpool_limits
def Wquant(v,w,p):
 ids=np.argsort(v);s=np.cumsum(w[ids]);return np.interp(p,s/s[-1],v[ids])
def bmat(x):
 J=x[:,1:,:]-x[:,:1,:]
 g=np.linalg.inv(J).transpose(0,2,1)
 g=np.concatenate([-g.sum(axis=1,keepdims=True),g],axis=1)
 b=np.zeros((len(x),6,12))
 for j in range(3):
  a=(j+1)%3;b[:,j,j::3]=g[:,:,j];b[:,j+3,j::3]=g[:,:,a];b[:,j+3,a::3]=g[:,:,j]
 return b
def stiff(xyz,tet,vol,mod):
 # T4 engineering shear; accumulate element blocks prior to symmetry reduction
 n=xyz.size;K=sp.csr_matrix((n,n))
 for i in range(0,len(tet),45000):
  v=tet[i:i+45000]
  b=bmat(xyz[v])
  ke=(b.transpose(0,2,1)@mod@b)*vol[i:i+45000,None,None]
  j=(v[:,:,None]*3+np.arange(3,dtype='int32')).reshape(-1,12)
  r=np.repeat(j,12,axis=1).ravel();c=np.tile(j,(1,12)).ravel()
  K=K+sp.coo_matrix((ke.ravel(),(r,c)),shape=(n,n)).tocsr()
 return K
def solve(K,F,mask):
 free=np.repeat(~mask,3)
 k=sp.tril(K[free][:,free],format='coo');n=int(free.sum())
 D=spmatrix(k.data,k.row.astype('int64'),k.col.astype('int64'),(n,n))
 cholmod.options['supernodal']=2
 ch=cholmod.symbolic(D);cholmod.numeric(D,ch)
 vec=matrix(F[free]);cholmod.solve(ch,vec)
 u=np.zeros_like(F);u[free]=A(vec)
 err=np.max(abs((K@u-F)[free]))/abs(F).max()
 return u,float(err)
def stress(u,xyz,tet,v,mod):
 ue=u.reshape(-1,3)[tet].reshape(-1,12,1)
 eps=np.vstack([(bmat(xyz[tet[i:i+45000]])@ue[i:i+45000]).squeeze(-1)for i in range(0,len(v),45000)])
 s=eps@mod.T
 energy=(s*eps).sum(1)*v
 xx,yy,zz,xy,yz,zx=eps.T
 e1=(xx+yy+np.hypot(xx-yy,xy))*.5
 e3=(xx+yy-np.hypot(xx-yy,xy))*.5
 xx,yy,zz,xy,yz,zx=s.T
 sx=(xx+yy+np.hypot(xx-yy,2*xy))*.5
 vm=np.sqrt(.5*((xx-yy)**2+(yy-zz)**2+(zz-xx)**2)+3*(xy**2+yz**2+zx**2))
 ix=np.argmax(e1)
 data={'peak_strain_at':xyz[tet[ix]].mean(axis=0).round(3),'peak_disp':np.linalg.norm(u.reshape(-1,3),axis=1).max()}
 for name,a in dict(plane_tension_pct=e1*100,plane_compression_pct=-e3*100,plane_tension_MPa=sx,normal_tension_MPa=zz,interlayer_shear_MPa=np.hypot(yz,zx),vm_MPa=vm).items():
  data[name]=np.r_[Wquant(a,v,[.95,.99,.999]),a.max()].round(5)
 return data,energy.sum(),e1
