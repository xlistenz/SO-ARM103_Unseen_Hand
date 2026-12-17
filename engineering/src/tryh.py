"""Diagnostic tool to try candidate cap extension surfaces without altering other parts."""
from shadecheck import *
from illustrate import plugmodels
import itertools
def dkit(a):
 z=DIR/a
 return [a+k for k in IDX if (z/(a+k+'.npz')).is_file()]
def get_h(k):
 a=k[0]
 with np.load(DIR/a/(k+'.npz')) as v:
  return tm.Trimesh(v['V'],v['F'],process=False)
def upload(a):
 ns,obs=colliders(a)
 for k in dkit(a):
  t=get_h(k)
  obs[k]=Item(t.apply_transform(paper(a)[k]['tr']))
 for k,v in plugmodels(a).items():
  obs[k]=Item(v['mesh']);ns[k]=v['node']
 return ns,obs
def partial(a,q,keys=None,travel=18,step=.75,lim=.35,verbose=False):
 ns,obs=upload(a);mat=fk(q)
 for k,x in obs.items():x.update(mat[ns[k]] if k not in ['C1','C2','USB','power'] else np.eye(4))
 stops={}
 for k in keys or dkit(a):
  if k[0]!=a:continue
  p=Item(get_h(k));tr=capxy(k,q);parent=linkbase(k)
  for h in np.arange(0.,travel+.01,step):
   if k.endswith('03'):delta=T(-max(0,h-3.),0,min(h,3.))
   else:delta=T(0,0,h)
   p.update(tr@delta)
   for i,b in obs.items():
    if i==k or (i==parent and h<=2.25):continue
    if p.lower(b)>lim:continue
    g=p.distance(b)
    if g>lim:continue
    if i not in stops.get(k,{}):stops.setdefault(k,{})[i]=[round(float(h),1),round(float(g),2)]
    stops[k][i][1]=min(round(float(g),2),stops[k][i][1])
   if npt(p)<lim:stops.setdefault(k,{}).setdefault('table',h)
 for k,x in obs.items():x.update(np.eye(4) if k not in ['C1','C2','USB','power'] else inv(J[0]))
 print(a,q.tolist(),stops,flush=True)
 return stops
def npt(p):
 lo=pts(p.tr,p.m.vertices)
 return lo[:,2].min()
def local(a,keys=None,step=4):
 ns,obs=upload(a)
 for k in keys or dkit(a):
  if k[0]!=a:continue
  m=get_h(k)
  result=mechanical(k,m,step)
  if result:print(k,result,flush=True)
if __name__=='__main__':
 for a in sys.argv[1]:
  local(a,sys.argv[2:])
  partial(a,SHOW,sys.argv[2:])
