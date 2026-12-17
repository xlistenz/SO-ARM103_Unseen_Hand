"""Review second layer stranding, including the actual first layer brim.
Reads the G-code derived footprint arrays, not model triangulations.
"""
from islands import *
from pathlib import Path
from scipy.spatial import cKDTree
def default():return ['F'+k for k in '03 04 22 23 32 33 42 43 05 13 24 25 34 35 41 52'.split()]+['L43']
import csv,os
def layer2(folder,name,w,what=.16):
 a,e=getpaths(folder,name,w);foot=.2
 u=a[a[:,2]+a[:,6]*.5<.201]
 v=a[(a[:,2]+a[:,6]*.5>.201)&(a[:,2]+a[:,6]*.5<foot+what+.001)]
 b=[np.load(f) for f in (folder/'paths').glob('%d_%d_Brim*.npy'%(w['plate'],w['identify_id']))]
 b=np.vstack(b) if b else np.zeros((0,8))
 e=e[e[:,2]+e[:,6]*.5<.201]
 if not len(v):return {}
 by=[]
 for n,(x,mult) in enumerate([(u,0.),(e,.20),(b,0.)]):
  if not len(x):continue
  p=np.vstack([r[None,:2]+r[None,3:5]*np.linspace(-.5,.5,2+int(np.linalg.norm(r[3:5])/.07))[:,None] for r in x])
  by.append((cKDTree(p),float(np.median(x[:,7]))/2+mult,n))
 def maximum(y):
  m=np.diff(np.r_[0,y.astype(int),0])
  return int(max(np.flatnonzero(m<0)-np.flatnonzero(m>0),default=0))
 areas=[];prev=[];lines=[]
 for j,r in enumerate(v):
  L=float(np.linalg.norm(r[3:5]));n=1+int(L/.07)
  p=r[None,:2]+r[None,3:5]*((np.arange(n)[:,None]+.5)/n-.5)
  air=np.ones(n,bool);g=np.ones(n,bool);side=np.zeros(n,bool)
  for tree,z,kind in by:
   delta=tree.query(p,distance_upper_bound=1.2)[0]-z-r[7]/2
   air&=delta>-.055
   if kind!=2:g&=delta>-.055
  if len(prev):
   cloud=np.vstack(prev)
   near=cloud[(abs(cloud[:,0]-r[0])<=abs(r[3])*.5+.65)&(abs(cloud[:,1]-r[1])<=abs(r[4])*.5+.65)]
   if len(near):side=cKDTree(near).query(p,distance_upper_bound=.46)[0]<.46
  prev.append(p)
  lines.append([maximum(air&~side)*L/n,maximum(air)*L/n,maximum(g&~side)*L/n,L,air.mean()*L,(air&~side).mean()*L,*r[:2]])
  areas.append((g&~air).mean()*L)
 m=A(lines);sel=np.argmax(m[:,0]);rr=v[sel]
 return dict(max_open_mm=m[:,0].max(),max_open_no_brim_mm=m[:,2].max(),max_without_side_mm=m[:,1].max(),
    total_free_mm=m[:,5].sum(),all_len_mm=m[:,3].sum(),on_brim_mm=sum(areas),critical_line=rr[:5],n_lines=len(v))
def analyse(folder):
 db=text_json(folder/'weights.json')['parts'];out={}
 for n,w in sorted(db.items()):
  key=n.split()[0]
  if n.startswith(('L','F')) and key not in default()+['L'+x[1:] for x in default() if x.startswith('F')]:continue
  if key.startswith('Q'):continue
  res=layer2(folder,n,w)
  if res:
   out[key]=res
   print(key,*(round(res[k],2) for k in ('max_open_mm','max_open_no_brim_mm','max_without_side_mm','total_free_mm','on_brim_mm')),res['critical_line'].round(1),flush=True)
 save_json(folder/'bedreach.json',out)
 return out
if __name__=='__main__':analyse(TMP/sys.argv[1])
