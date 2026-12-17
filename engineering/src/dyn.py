"""Spatial rigid-body loads. Units of inputs: g, mm, degrees, seconds. Output N m.
Mass moments in g mm^2 are about individual centroids. No hardware connection."""
from frames import *
from scipy.spatial.transform import Rotation
G=9.80665
TRATED=10*G/100
TCP=np.array([0.,0.,-(WRIST_TO_FRAME+FRAME_TIP)])
def batch(q):
 q=np.atleast_2d(q);n=len(q)
 nodes=[np.broadcast_to(J[0],(n,4,4))]
 for i,a in enumerate(np.deg2rad(q.T)):
  r=np.broadcast_to(np.eye(4),(n,4,4)).copy()
  r[:,0,0]=r[:,1,1]=np.cos(a)
  r[:,1,0]=np.sin(a);r[:,0,1]=-r[:,1,0]
  nodes.append(nodes[-1]@J[i+1]@r)
 return np.asarray(nodes)
def point(m,p):return m[...,:3,3]+m[...,:3,:3]@p
def project(q,p=TCP):return point(batch(q)[5],p)
def inertia_add(m,x):return m*(np.eye(3)*x.dot(x)-np.outer(x,x))
def grouped(rows,payload=0,p=TCP,cam=0):
 sums={}
 def add(i,m,x,I):
  if i not in sums:sums[i]=[0.,np.zeros(3),np.zeros((3,3))]
  r=sums[i];r[0]+=m;r[1]+=m*x;r[2]+=I+inertia_add(m,x)
 for row in rows:add(row['node'],row['g'],A(row['com']),A(row['inertia']))
 if payload:add(5,payload,A(p),np.diag([1,1,1])*payload*30**2/6)
 if cam:add(5,cam,np.array([49,0,-38.]),np.diag([1,1,1])*cam*32**2/6)
 for i,(m,first,second) in sums.items():
  x=first/m
  sums[i]=[m,x,second-inertia_add(m,x)]
 return sums
def gravity(nodes,masses,end=5):
 """Return torques to hold the specified pose. Gravitational acceleration is -Z."""
 n=nodes.shape[1];tau=np.zeros((n,end));moment=np.zeros((n,3));mass=0.
 for i in range(min(len(nodes)-1,max(masses)),0,-1):
  if i in masses:
   m,x,I=masses[i];mass+=m;moment+=m*point(nodes[i],x)
  if i>end:continue
  lever=moment-mass*nodes[i,:,:3,3]
  ax=nodes[i,:,:3,2]
  tau[:,i-1]=(lever[:,1]*ax[:,0]-lever[:,0]*ax[:,1])*(G*1e-6)
 return tau
def motion(q,dq,ddq,masses,tip=TCP,ext_force=None):
 """Inverse dynamics by recursive angular velocities and acceleration of link origins,
 then summing body wrenches projected on the upstream revolute axes."""
 q=np.atleast_2d(q);n=q.shape[0];nodes=batch(q)
 v=np.broadcast_to(np.deg2rad(dq),q.shape);acc=np.broadcast_to(np.deg2rad(ddq),q.shape)
 w=np.zeros((n,3));dw=w.copy();a=w.copy()
 a[:,2]=G*1000
 t=np.zeros_like(q,dtype=float)
 def dot(x,y):return (x*y).sum(-1)
 def mul(m,x):return (m@x[...,None])[...,0]
 def wrench(i,r,f,m):
  for j in range(1,i+1):
   t[:,j-1]+=dot(np.cross(r-nodes[j,:,:3,3],f)+m,nodes[j,:,:3,2])
 def d2(x,w,dw):return np.cross(dw,x)+np.cross(w,np.cross(w,x))
 for i in range(1,len(nodes)):
  o=nodes[i,:,:3,3];ax=nodes[i,:,:3,2]
  a+=d2(o-nodes[i-1,:,:3,3],w,dw)
  vel=v[:,i-1:i]*ax
  dw+=acc[:,i-1:i]*ax+np.cross(w,vel);w+=vel
  if i not in masses:continue
  mass,x,I=masses[i]
  R=nodes[i,:,:3,:3];I=R@I@R.transpose(0,2,1)
  dx=R@x
  wrench(i,o+dx,mass*(a+d2(dx,w,dw)),mul(I,dw)+np.cross(w,mul(I,w)))
 if ext_force is not None:wrench(5,point(nodes[5],tip),-A(ext_force)*1e6,0)
 return t*1e-9
def solve_plane(x,z,pitch,roll=2.789,side=0,elbow=1):
 """Analytic two-link inverse in the yaw plane for user-selected downward pitch, tip and roll."""
 x,z,pitch=np.broadcast_arrays(x,z,pitch)
 pitch=np.radians(pitch)
 r=x-30.3992-(61.1-TCP[2])*np.cos(pitch)
 h=z-119.+(61.1-TCP[2])*np.sin(pitch)
 u=np.hypot(112.57,28);v=np.hypot(134.9,5.2)
 beta0=np.arctan2(112.57,28.);beta1=np.arctan2(5.2,134.9)
 c=(r*r+h*h-u*u-v*v)/(2*u*v)
 elbowangle=elbow*np.arccos(np.clip(c,-1,1))
 angle=np.arctan2(h,r)+np.arctan2(v*np.sin(elbowangle),u+v*np.cos(elbowangle))
 a=beta0-angle;b=elbowangle+beta1-beta0;d=pitch-a-b
 q=np.stack([0*a+side,np.degrees(a),np.degrees(b),np.degrees(d),0*a+roll],axis=-1)
 return q,(abs(c)<=1.)&np.all((q>=LIMIT[:5,0])&(q<=LIMIT[:5,1]),axis=-1)
