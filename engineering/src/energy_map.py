"""Fraction of elastic energy per region. Probe local torsion and bending explicitly."""
from stiffness import *
from pathlib import Path
import sys
def energy(key,size,tag,case,old=False):
 t=(TMP.parent/'UHcad1215'/'tet' if old else DIR)
 name=key+'_'+str(size)
 a,p,v=key.split('_')
 data=text_json((Path('../v01')/FOLD if old else FOLD)/(name+tag+'.json'))
 with np.load(t/(name+'.npz')) as ar:tet,xyz,vol=[ar[k] for k in ['tet','xyz','vol']]
 with np.load(t/(name+tag+'_res.npz')) as ar:u,mod=[ar[k] for k in ['u','mod']]
 ref=text_json('../v01/03_analysis/anchor_'+a+'.json')
 load=loads(a,p,ref,data,cases(a)[case]);f=load['load']
 U=u@f
 el=xyz[tet];s=Bmatrix(el)
 strain=(s@U[tet].reshape((-1,12,1)))[:,:,0]
 q=np.einsum('ij,ij->i',strain@orthogonal(),strain)
 y=vol*mod*q
 mid=el.mean(1)
 if p=='fore':
  mid[:,1]=-20.-mid[:,1]
  mid[:,2]*=-1.
 return mid,y,vol*mod,y/(vol*mod),np.linalg.norm(load['delta'])
def diagnose(key,size=2.4,tag='_P2',old=False):
 a,p,variant=key.split('_');dist=p=='fore'
 case=['pickup_100','straight_100'] if a=='F' else ['trigger','teach_down']
 for c in case:
  r,y,v,stress,d=energy(key,size,tag,c,old)
  x,h,z=r.T
  bins=np.array([-100,-22,-14,1,10,22,33,45,52,60,85])
  hbin=np.array([-10,7,18,25,42.])
  counts=np.histogram(x,bins,weights=y)[0]
  m=np.histogram(x,bins,weights=v)[0]*DENS
  print(key,tag,c,'delta',round(d,4),'sumq',round(y.sum(),3),'% x',np.rint(counts/y.sum()*100).astype(int),'q/g',np.round(counts/m,2))
  if c!=case[0]:continue
  winner=np.argmax(counts)
  for idx,s in enumerate([z<0.,z>=0.]):
   hist=np.histogram2d(x[s],h[s],bins=[bins,hbin],weights=y[s])[0]*100./y.sum()
   print(('lo ' if not idx else 'hi ')+'% on side',round(hist.sum(),2),'x=',np.round(hist.sum(1),2),'worst X group % by height',np.round(hist[winner],2))
  u=stress>np.quantile(stress,.998)
  import scipy.spatial
  kd=scipy.spatial.cKDTree(r)
  pts=r[u]
  vals=kd.query_ball_point(pts,2.28)
  t=A([np.average(stress[ids],weights=v[ids]) for ids in vals])
  out=[]
  for i in np.argsort(-t):
   if out and np.min(np.linalg.norm(A(out)-pts[i],axis=1))<6.:continue
   out.append(pts[i])
   if len(out)>3:break
  print('centres',A(out).round(1).tolist())
if __name__=='__main__':
 for k in sys.argv[1:]:
  a=k[0];p='upper' if k[1]=='2' else 'fore'
  s=k[3:];key=a+'_'+p+'_'+s
  if s in ['V','W']:diagnose(key,2.,'_print',True)
  else:diagnose(key)
