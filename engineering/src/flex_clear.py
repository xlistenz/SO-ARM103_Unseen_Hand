"""Constrained refit for the two mobile BUS loops near neighbouring hoods."""
from loftwire import *
from tones import SHOW
from scipy.ndimage import distance_transform_edt as edt
import os,time,shutil
def baseline(arm,key):return dict(np.load(folder(arm,key,'d5')))
def tour(a):
 b=read_bank(a,'d5')
 print('input',a)
 data=installed(a)
 m=linkmeshes(data,40.)
 for key in ('12b','45a'):
  p=baseline(a,key);k=FLEX[key]
  for i in [0,len(p['X'])//2,-1]:
   q=ZERO.copy();q[k-1]=p['a'][i];h=Harness(a,q)
   arc,L=pathspec(h,key);x=p['X'][i]
   t=inv(h.n[2] if k==1 else h.n[3])
   ideal=pts(t,pts(h.n[PARENT[key]],p['p'][i]))
   curve,_,kap=arc.sample(x,241)
   print(key,q[k-1],'warm error',vec(uniform_sample(curve,181)-pts(h.n[PARENT[key]],p['p'][i])).max())
   print('curve',np.c_[ideal,vec(ideal[:,:2])][::15].round(2))
   print('hood',m[a+('23' if k==1 else '32')].bounds.round(2))
   print('gap',h.ff.query(curve)[0].min()-BUS)
   r,v,u=arc.optimize(h.ff,L,warm=x,clear=.705,maxiter=235,favor=(arc.t@arc.points(x),.024),factor=2.1)
   print(v['L'],v['R'],v['clear'],selfclash(u,arc.r), v['n'])
   print('other',[(t,round(v.min(),1),round(v.max(),1)) for t in (['23a','23b'] if key=='12b' else ['34b','45b','56a']) for v in [vec(pts(inv(h.n[2]),splines(a,q,b)[t])[:,:2])]])
if __name__=='__main__':tour('F')
