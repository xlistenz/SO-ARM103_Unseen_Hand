"""Recompute constant-length mobile loops against the assembled hoods.
12b is on J1. Optimise against the union of J2 poses; the result is independent
of J2. Solve the wrist loop 45a against its current J4 angle and neighbour 32.
All endpoints, endpoint tangents, plug offsets and length targets are frozen.
"""
from loftwire import *
from tones import SHOW
import time,os,shutil
from pathlib import Path
root=TMP/'cablesH';root.mkdir(exist_ok=True)
def sweep(a):
 # J2 local field, for the part of loop 12b approaching the rotator.
 # Direct minimum of 161 trilinear interpolations re-sampled at .475 mm.
 gg,oo=read_grid(a,2,'final',40);step=.475;org=A([-5.,-20.,31.])
 shape=tuple(np.ceil((A([42.,39.,79.])-org)/step).astype(int))
 x=(np.indices(shape).reshape(3,-1).T*step+org).copy(order='C')
 ds=np.full(len(x),10.);gr=np.zeros_like(x)
 for v in seq(2,1.):interp(x,R('z',-v),gg,oo,CELL,ds,gr)
 return ds.reshape(shape),org,step
class FieldSweep:
 def __init__(self,h,s):
  self.h=h;self.t=inv(h.n[2]);self.s=s
 def query(self,p,links=None):
  d,g=self.h.ff.query(p,links)
  interp(p,self.t,*self.s,d,g)
  return d,g
def raw(a,key):
 return dict(np.load(TMP/'cables'/(a+'_'+key+'_d5.npz')))
def refit(a,key,skip=1):
 base=raw(a,key);P=base['p'];angles=base['a']
 pr=key=='12b';joint=FLEX[key];tic=time.monotonic()
 field=sweep(a) if pr else None
 print('init',a,key,time.monotonic()-tic,flush=True)
 ids=sorted(set(range(0,len(P),skip))|{len(P)-1,np.argmin(abs(angles-SHOW[joint-1]))})
 rows=[];rr=[];xx=[]
 for i in ids:
  v=angles[i];q=ZERO.copy();q[joint-1]=v;h=Harness(a,q);arc,L=pathspec(h,key)
  ff=FieldSweep(h,field) if pr else h.ff
  c=base['X'][i];ref=arc.t@arc.points(c)
  # Small restraint keeps adjacent solutions on one continuous branch.
  x,info,path=arc.optimize(ff,L,warm=c,clear=.76 if pr else .695,maxiter=165,
          favor=(ref,.034),factor=1.85)
  u=pts(inv(h.n[PARENT[key]]),uniform_sample(path,181))
  jump=vec(u-P[i]).max()
  z=[v,info['L'],L,abs(info['L']-L),info['R'],info['clear'],int(selfclash(path,BUS)),info['E'],info['n']]
  if skip>1 or len(rows)%40==0 or z[5]<.42 or z[3]>.07 or z[6] or z[4]<arc.R-.01:
   print(a,key,i,np.round(z,4),round(jump,3),round(time.monotonic()-tic,1),flush=True)
  rows.append(z);rr.append(u);xx.append(x)
  if len(rows)>1 and vec(u-rr[-2]).max()>.9*skip:
   print('jump',v,vec(u-rr[-2]).max(),flush=True)
 S=A(rows);rr=A(rr)
 print(a,key,'err R gap self E jump delta',np.round([S[:,3].max(),S[:,4].min(),S[:,5].min(),S[:,6].max(),S[:,7].max(),vec(np.diff(rr,axis=0)).max(),vec(rr-P[ids]).max()],4),flush=True)
 if skip==1:
  np.savez_compressed(root/(a+'_'+key+'_d5.npz'),a=angles,p=rr,score=S,X=A(xx))
if __name__=='__main__':
 for a in sys.argv[1]:
  for k in sys.argv[3:] or ['12b','45a']:refit(a,k,int(sys.argv[2]))
