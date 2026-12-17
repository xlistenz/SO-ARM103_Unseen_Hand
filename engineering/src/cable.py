"""Continuous side-loaded lead paths. Constrained cubic splines with analytical derivatives
and clearance, bend and arclength penalties. This is a geometric feasibility calculation,
not a cable dynamics or connector pull-out simulation. All dimensions are in mm.
"""
from distancefield import *
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
from scipy.optimize import minimize
from dataclasses import dataclass
import itertools,math
ZERO=np.r_[0.,0.,0.,0.,2.789,40.]
V0=fk(ZERO)
UP=np.r_[0.,0.,1.];RIGHT=np.r_[1.,0.,0.];LEFT=np.r_[0.,1.,0.]
def vec(x):return np.sqrt(np.sum(x*x,axis=-1))
def unit(x):return x/vec(x)[...,None]
def length(p):return np.sum(vec(np.diff(p,axis=0)))
def uniform_sample(p,n,domain=None):
 d=np.r_[0.,np.cumsum(vec(np.diff(p,axis=0)))]
 if domain is None:domain=np.linspace(0.,1.,n)
 return np.column_stack([np.interp(domain*d[-1],d,p[:,i]) for i in range(3)])
def xform(t,X):
 return pts(t,X[0]),t[:3,:3]@X[1]
def ecode(p,d):return np.array(p,dtype=float),unit(A(d,dtype=float))
def straight(X,Y,step=.8):return np.linspace(X[0],Y[0],2+int(vec(Y[0]-X[0])/step))
def linkpath(ns,i,p):return pts(ns[i]@inv(V0[i]),p)
def pose_guide(t):return pts(t,[0.,0.,3.315]),t[:3,0],t[:3,2]
def get_tip(ns,i,sign=1):
 if i==0:
  # XIAO exit envelope, centre of assumed rear edge in place of Waveshare.
  return ecode([-87.4,14.75,59.25],[-1,0,0])
 return xform(ns[i-1]@VM[i],ecode([-1.50,sign*4.95,-22.10],[0,0,-1]))
def spline_matrices(n,N):
 t=np.linspace(0.,n,N)
 cs=CubicSpline(np.arange(n+1),np.eye(n+3)[1:-1],axis=0,bc_type=((1,np.eye(n+3)[0]),(1,np.eye(n+3)[-1])))
 return tuple(cs(t,i) for i in range(3))
@lru_cache(None)
def mats(n,N):return spline_matrices(n,N)
@dataclass
class Arc:
 # End directions u and v point along the cable as it goes from first to last
 p:np.ndarray
 u:np.ndarray
 q:np.ndarray
 v:np.ndarray
 mid:np.ndarray
 n:int
 R:float
 r:float
 h:float=0.
 def __post_init__(self):
  self.p=A(self.p);self.q=A(self.q)
  self.u=unit(A(self.u));self.v=unit(A(self.v))
  self.mid=A(self.mid,dtype=float).reshape(-1,3)
  initial=np.vstack((self.p,self.mid,self.q))
  if self.h<=0:self.h=length(initial)/self.n
  self.x0=np.r_[uniform_sample(initial,self.n+1)[1:-1].ravel(),self.h,self.h]
  self.N=self.n*10+1
  self.t,self.s,self.a=mats(self.n,self.N)
 def points(self,X):
  return np.vstack((self.u*X[-2],self.p,X[:-2].reshape(-1,3),self.q,self.v*X[-1]))
 def gradient(self,g):
  return np.r_[g[2:-2].ravel(),g[0]@self.u,g[-1]@self.v]
 def sample(self,X,N):
  t,s,a=mats(self.n,N)
  c=self.points(X);d=s@c;dd=a@c
  speed=vec(d)
  theta=vec(np.cross(d,dd))/np.maximum(speed,1.e-4)**3
  return t@c,speed,theta
 def optimize(self,field,L=None,warm=None,links=None,clear=.65,other=None,maxiter=150,favor=None,factor=1.0,verbose=False):
  # Objective is geometric arclength + bend energy, or least-bend shape if length is fixed.
  # A weak speed penalty keeps cubic interpolation samples from accumulating at the ends.
  n=self.n;N=self.N
  lam=1.0 if L is None else .10
  pr=self.r+clear;R=self.R+.15
  ds=1./10;quad=np.full(N,ds);quad[[0,-1]]=ds*.5
  h=L/n if L else self.h
  mine=np.zeros(N)
  U=self.u;V=self.v
  def obj(x):
   C=self.points(x)
   p=self.t@C;v=self.s@C;a=self.a@C
   vv=(v*v).sum(axis=1)+1.e-9
   sp=np.sqrt(vv)
   # normal acceleration (the cross product formula) without a cancellation at zero
   al=(v*a).sum(axis=1)/vv
   na=a-v*al[:,None]
   an=np.sqrt((na*na).sum(axis=1)+1.e-15)
   k=an/vv
   l=sp@quad
   dl=0. if L is None else l-L
   pdev=sp-l/n
   # keep derivative speed regular without biasing the physical length
   reg=.75/max(h,2.)
   kk=k*R
   ks=np.maximum(kk-1.,0.)
   kr=.075 if L is None else .30
   ef=h*(kr*kk*kk+factor*150.*ks*ks)
   value=lam*l+factor*8.*dl**2+quad@(reg*pdev*pdev+ef)
   dlx=(lam+factor*16.*dl+2.*reg*pdev)*quad/sp
   dkx=h*R*quad*(2.*kr*kk+factor*300.*ks)
   ga=na*(dkx/(an*vv))[:,None]
   gv=v*(dlx-2.*k*dkx/vv)[:,None]-al[:,None]*ga
   d,g=field.query(p,links)
   z=np.minimum(d-pr,0.)
   pen=factor*18.*h
   value+=pen*quad@(z*z)
   gp=g*(2.*pen*quad*z)[:,None]
   if other is not None:
    for tree,safe in other:
     dd,where=tree.query(p,distance_upper_bound=pr+safe)
     active=np.isfinite(dd)
     dz=dd[active]-pr-safe
     value+=pen*quad[active]@(dz*dz)
     gp[active]+=(p[active]-tree.data[where[active]])*((2.*pen*quad[active]*dz)/np.maximum(dd[active],1.e-8))[:,None]
   if favor is not None:
    ref,strength=favor
    df=p-ref
    value+=strength*quad@((df*df).sum(axis=1))
    gp+=df*(2.*strength*quad)[:,None]
   grad=self.gradient(self.t.T@gp+self.s.T@gv+self.a.T@ga)
   return value,grad
  start=warm if warm is not None else self.x0
  opt=minimize(obj,start,jac=True,method='L-BFGS-B',bounds=[(None,None)]*(len(start)-2)+[(h*.23,h*2.4)]*2,
              options=dict(maxiter=maxiter,ftol=2.e-9,maxcor=17,maxls=28))
  X=opt.x
  p,sp,k=self.sample(X,max(121,self.n*22+1))
  d,_=field.query(p,links)
  dd=np.min(d)
  info={'L':length(p),'R':1./np.max(k),'clear':dd-self.r,'contact':p[np.argmin(d)],'tight':p[np.argmax(k)],'n':opt.nit,'E':opt.fun,'speed':(sp.min(),sp.max())}
  if other:info['spacing']=min(tree.query(p)[0].min()-self.r-safe for tree,safe in other)
  if verbose:print('route',np.round([info['L'],info['R'],info['clear'],opt.fun],2),opt.nit,'near',info['contact'].round(1),'bend',info['tight'].round(1))
  return X,info,p
def arc(a,b,mid=[],R=7.5,r=1.65,n=None):
 if n is None:n=max(4,round(length(np.vstack([a[0],*mid,b[0]]))/10))
 return Arc(*a,*b,mid,n,R,r)
def reverse(t):return (t[0],-t[1])
@lru_cache(None)
def data_for(arm):
 return text_json(cachepath(arm,'final')/'manifest.json')
class Harness:
 def __init__(self,arm='F',q=ZERO,w=40):
  self.q=np.array(q);self.arm=arm;data=data_for(arm)
  self.n=fk(self.q)
  self.ff=Field(arm,self.q,w=w)
  self.g={}
  for k,i in data.items():
   if i['label'] in ['BUS','CAM','BUS_S','CAM_S']:
    self.g[k[1:]]=pose_guide(self.n[i['node']]@A(i['tr']))
 def port(self,i,sign=1):
  if i==6 and self.arm=='F':
   # Front of cable model starts 2.7 beyond the protruding plug face.
   return xform(self.n[5]@GR0,ecode([4.95*sign,14.,-47.70],[0,0,-1]))
  return get_tip(self.n,i,sign)
 def guide(self,code,sign=1,over=.10):
  c,a,z=self.g[code]
  a=a*sign
  h=(7.60 if code in ['03','04','12','13','41','42','43'] else 16.52)+over
  return (c-h*a,a),(c+h*a,a)
 def map(self,i,p):
  return linkpath(self.n,i,p)
 def over(self,i,v):
  return (self.n[i]@inv(V0[i]))[:3,:3]@A(v)
 def frames(self):
  return {k:(v[0].round(1),v[1].round(2)) for k,v in self.g.items()}
def test(yaw=0,arm='F'):
 q=ZERO.copy();q[0]=yaw;h=Harness(arm,q)
 a,b=h.guide('04')
 c,d=h.guide('12')
 m=h.port(1,1);end=reverse(h.port(2,1))
 mid=[np.r_[-17.,13.,20.],np.r_[-25.,27.,25.]]
 args=[(m,a,mid),(b,c,[np.r_[-4.,38.,68.],h.map(1,[20.,36.,68.])]),(d,end,[[*end[0][:2],101.]])]
 total=0.
 for j,(s,t,points) in enumerate(args):
  cur=arc(s,t,points,n=[6,9,5][j])
  x,info,p=cur.optimize(h.ff,verbose=True,maxiter=230)
  total+=info['L']
 print('L',round(total+30.8,2))
if __name__=='__main__':
 for a in sys.argv[1:] or [0,45,-65]:test(float(a))
