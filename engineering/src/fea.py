"""Full re-meshed links, anisotropic stiffness and local print-density approximation from Studio toolpaths.
Inputs are X1C PETG sliced toolpath samples and tetrahedral gmsh meshes. Units mm, N, MPa.
The static condensation retains six DOFs at the next joint and a passive idler rotation at the proximal fork.
"""
from frames import *
from scipy import sparse as sp
from scipy.ndimage import gaussian_filter,map_coordinates
from scipy.sparse.linalg import splu
from studio import save_json,text_json
import time,sys,csv,gc
DIR=TMP/'tet'
FOLD=Path('03_analysis/fea');FOLD.mkdir(exist_ok=True)
DENS=.00127
def orthogonal():
 # Local CAD +Y is the build normal for the upper, -Y for forearm. Print plane is XZ.
 ex=1300.;ey=920.;nu=.32;mu=325.
 S=np.diag([1/ex,1/ey,1/ex,1/mu,1/mu,2*(1+nu)/ex])
 for i,j in [(0,1),(0,2),(1,2)]:S[i,j]=S[j,i]=-nu/ex
 return np.linalg.inv(S)
def lever(r):
 # rows give translation of a rigid section under [tx,ty,tz,rx,ry,rz]
 h=np.zeros((len(r),3,6));h[:,:,:3]=np.eye(3)
 for i in range(3):h[:,:,3+i]=np.cross(np.eye(3)[i],r)
 return h.reshape(-1,6)
def constraints(xyz,p,bore=1.70):
 upper=p=='upper'
 center=np.array([65.085,12.,0.]) if upper else A([64.8499,-32.,0.])
 endpoint=np.array([-47.485,40.,0.]) if upper else A([-70.05,-37.2,0.])
 x,y,z=xyz.T
 dx,dy,dz=(xyz-center).T
 r=np.hypot(abs(dx)-4.94975,abs(dy)-4.94975)
 # proximal M3 bores and their seating annuli on each Ø14 PCD
 prox=(r<=bore)&(abs(z)>=18.16)&(abs(z)<=21.74)
 prox|=(r<=2.64)&((abs(abs(z)-18.20)<.025)|(abs(abs(z)-21.70)<.025))
 powered=prox&(z>0);idler=prox&(z<0)
 # distal motor case held by mounting screw holes, seats and mounting ears
 if upper:
  xx=abs(x+47.485)
  rp=np.hypot(abs(x+(47.485 if bore>=1.69 else 47.40))-10.25,y-11.)
  rn=np.hypot(xx-10.25,y-7.2)
  load=(rp<1.41)&(z>=15.38)&(z<=17.63)|(rn<1.41)&(z<=-16.38)&(z>=-18.63)
  load|=(abs(z-15.4)<.025)&(xx>7.)&(xx<12.46)&(y>4.73)&(y<16.)
  load|=(abs(z+16.4)<.025)&(xx>7.)&(xx<12.46)&(y>4.73)&(y<14.)
 else:
  rp=np.hypot(x+41.05,y+26.95);rn=np.hypot(x+37.25,y+26.95)
  load=(rp<1.41)&(z>=15.38)&(z<=17.63)|(rn<1.41)&(z<=-16.38)&(z>=-18.63)
  # areas against forearm case bracket; the separate cap is treated as rigid
  load|=(abs(z-15.4)<.025)&(x>-53.6)&(x<-34.82)&(y>-30.21)&(y<-24.78)
  load|=(abs(z+16.4)<.025)&(x>-50.8)&(x<-34.82)&(y>-39.0)&(y<-24.78)
 assert all(num>10 for num in [powered.sum(),idler.sum(),load.sum()]),(powered.sum(),idler.sum(),load.sum())
 # free nodal DOFs then passive rotation, then motor mount translations/rotations
 free=np.flatnonzero(np.repeat(~(prox|load),3));n=len(free)
 I=np.r_[free,np.flatnonzero(np.repeat(idler,3)),np.repeat(np.flatnonzero(np.repeat(load,3)),6)]
 J=np.r_[np.arange(n),np.full(idler.sum()*3,n),np.tile(n+1+np.arange(6),3*load.sum())].astype('int32')
 E=np.r_[np.ones(n),lever(xyz[idler]-center)[:,5],lever(xyz[load]-endpoint).ravel()]
 m=sp.coo_matrix((E,(I,J)),shape=(xyz.size,n+7)).tocsr();m.eliminate_zeros()
 return m,dict(powered=powered.sum(),idler=idler.sum(),load=load.sum(),root=center,port=endpoint)
def samples(r,meta):
 # Split lines at not more than 0.65 mm spacing. Use midpoints and conserve extrusion.
 n=np.maximum(1,np.ceil(np.hypot(r[:,3],r[:,4])/.65)).astype('int32')
 ix=np.repeat(np.arange(len(n)),n);f=(np.arange(len(ix))-np.repeat(np.cumsum(n)-n,n)+.5)/n[ix]-.5
 xyz=r[ix,:3].copy();xyz[:,:2]+=r[ix,3:5]*f[:,None]
 m=inv(A(meta['source']))
 returns=pts(m,xyz+meta['bed_to_mesh'])
 return returns,r[ix,5]/n[ix]*np.pi*.875**2
def density(xyz,tet,V,folder,item,sigma=1.40):
 # ratio of spatially smoothed deposited volume to CAD volume. Same kernel in both
 # fields, so planar free surfaces and the outside of bores do not lose half the mass.
 folder=Path(folder);meta=text_json(folder/'centers.json')[item]
 paths=np.load(folder/'paths'/(item+'.npy'))
 points,g=samples(paths,meta);total=g.sum()
 cell=.85;origin=xyz.min(axis=0)-6.
 shape=tuple(np.ceil((xyz.max(0)+6.-origin)/cell).astype('int32'))
 def grid(p,v):
  c=np.floor((p-origin)/cell).astype('int32')
  ind=np.ravel_multi_index(c.T,shape,mode='clip')
  return np.bincount(ind,weights=v,minlength=np.prod(shape)).reshape(shape)
 spatial=grid(points,g);del points,g,paths
 q=xyz[tet]
 mid=q.mean(axis=1)
 # 8 integration points in each tetrahedron
 void=np.zeros(shape)
 for alpha in [.18,.68]:
  for j in range(4):void+=grid(mid*(1-alpha)+q[:,j,:]*alpha,V/8.)
 crds=((mid-origin)/cell-.5).T
 def sm(a):return map_coordinates(gaussian_filter(a,sigma=sigma/cell),crds,order=1)
 fs=sm(spatial)/np.maximum(sm(void),1.e-8)
 l,h=0.,5.
 for _ in range(36):
  f=.5*(l+h);rho=np.clip(fs*f,.09,1.)
  if V@rho<total:l=f
  else:h=f
 assert abs(V@rho-total)<.001*total
 return rho,total
def Bmatrix(v):
 d=v[:,1:,:]-v[:,:1,:]
 grad=np.linalg.inv(d).transpose(0,2,1)
 g=np.concatenate([-grad.sum(axis=1,keepdims=True),grad],axis=1)
 b=np.zeros((len(v),6,12))
 for j in range(3):
  b[:,j,j::3]=g[:,:,j]
  a=(j+1)%3
  b[:,j+3,j::3]=g[:,:,a];b[:,j+3,a::3]=g[:,:,j]
 return b
def ksolid(xyz,tet,e,V,D):
 n=xyz.size;k=sp.csr_matrix((n,n));nchunk=58000
 for first in range(0,len(tet),nchunk):
  sel=slice(first,first+nchunk)
  q=tet[sel]
  b=Bmatrix(xyz[q])
  ed=(q[:,:,None]*3+np.arange(3,dtype='int32')).reshape((-1,12))
  kk=b.transpose(0,2,1)@(D@b)*(V[sel]*e[sel])[:,None,None]
  I=np.repeat(ed,12,axis=1).ravel();J=np.tile(ed,(1,12)).ravel()
  k+=sp.coo_matrix((kk.ravel(),(I,J)),shape=(n,n)).tocsr()
  del b,ed,kk,I,J
 k.eliminate_zeros()
 return k
def ldlsolve(k,F):
 try:
  from cvxopt import cholmod,matrix,spmatrix
 except ImportError:
  return splu(k.tocsc(),permc_spec='MMD_AT_PLUS_A',diag_pivot_thresh=0,options={'SymmetricMode':True}).solve(F)
 core=sp.tril(k).tocoo()
 q=spmatrix(core.data,core.row,core.col,k.shape)
 del core
 r=matrix(F)
 cholmod.options['supernodal']=2
 decomp=cholmod.symbolic(q)
 cholmod.numeric(q,decomp)
 cholmod.solve(decomp,r)
 return np.array(r)
def solve(key,size=3.,folder=None,alpha=1.60,tag='',source_name=None):
 tic=time.time()
 arm,p,scheme=key.split('_')
 mesh=np.load(DIR/(key+'_'+str(float(size))+'.npz'))
 xyz=mesh['xyz'];tet=mesh['tet'];V=mesh['vol'];quality=mesh['quality']
 M,con=constraints(xyz,p,1.575 if scheme in 'ABCDEGHIJKLMNPQRS' else 1.70)
 if folder is None:folder=TMP/('bench' if scheme in 'ABCDE' else 'bench2')
 item=source_name or (arm+('20' if p=='upper' else '30')+'_'+scheme)
 rho,total=density(xyz,tet,V,folder,item)
 mod=rho**alpha
 D=orthogonal()
 K=ksolid(xyz,tet,mod,V,D)
 ee=K.diagonal()
 assert ee.min()>0
 km=M.T@K@M;del K
 scale=1/np.sqrt(km.diagonal())
 sk=sp.diags(scale)
 A0=sk@km@sk;del km
 nodemass=np.bincount(tet.ravel(),weights=np.repeat(V*rho*DENS*.25,4),minlength=len(xyz))
 bodyforce=nodemass[:,None,None]*np.eye(3)[None,:,:]*.00980665
 F=np.zeros((M.shape[1],9))
 F[-6:,:6]=np.eye(6)
 F[:,6:]=M.T@bodyforce.reshape((-1,3))
 print(key,size,len(xyz),len(tet),'fraction',round(total/V.sum(),4),'t',round(time.time()-tic,3),flush=True)
 U=ldlsolve(A0,F*scale[:,None])
 rr=np.linalg.norm((A0@U)/scale[:,None]-F,axis=0)/np.linalg.norm(F,axis=0)
 assert rr.max()<1.e-4,rr
 del A0,sk
 U*=scale[:,None]
 C=U[-6:,:].copy();u=(M@U).reshape(-1,3,9)
 assert np.linalg.norm(C[:,:6]-C[:,:6].T)<1.e-7
 vm=FOLD/(key+'_'+str(size)+tag+'.json')
 sv=dict(key=key,size=size,nodes=len(xyz),elements=len(V),volume_mm3=V.sum(),mass_g=total*DENS,occupied=total/V.sum(),alpha=alpha,
     smallestSICN=quality.min(),quality01=np.percentile(quality,1),poor_fraction=V[quality<.01].sum()/V.sum(),constraints=con,
     residual=rr.max(),C=C,seconds=time.time()-tic)
 save_json(vm,sv)
 np.savez_compressed(DIR/(key+'_'+str(float(size))+tag+'_res.npz'),u=u,rho=rho,mod=mod)
 print(key,'C diagonal *1e6',np.round(np.diag(C)*1e6,4),'t',round(time.time()-tic,3),flush=True)
 return sv
if __name__=='__main__':
 for k in sys.argv[2:]:solve(k,float(sys.argv[1]));gc.collect()
