"""Local swept clearance and flex-line envelope for the extended hoods. Angles in degrees."""
from lace import *
from shade import *
from desk import fixtures
from rangecheck import Item,compound,gap
from scipy.spatial import cKDTree
import time,traceback
from functools import lru_cache
def linkbase(k):
 return k[0]+{'03':'02','04':'01','05':'01','13':'11','41':'40','42':'40','43':'40','52':'50'}.get(k[1:],k[1]+'0')
def wgap(t,k,key,r,step=4):
 m,w=plines(k,key,r,step)
 # closest coarse proxy on a tessellation, only for rapid prototyping
 from vtkmodules.vtkCommonDataModel import vtkCellArray,vtkPolyData
 from vtkmodules.vtkCommonCore import vtkPoints
 from vtkmodules.vtkFiltersCore import vtkImplicitPolyDataDistance
 from vtkmodules.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray
 p=vtkPoints();p.SetData(numpy_to_vtk(np.array(t.vertices),deep=True))
 c=vtkCellArray();c.SetCells(len(t.faces),numpy_to_vtkIdTypeArray(np.column_stack([np.full(len(t.faces),3,dtype=np.int64),t.faces]).ravel(),deep=True))
 pd=vtkPolyData();pd.SetPoints(p);pd.SetPolys(c)
 f=vtkImplicitPolyDataDistance();f.SetInput(pd)
 v=w.reshape(-1,3);v=v[np.all((v>=t.bounds[0]-4.)&(v<=t.bounds[1]+4.),axis=1)]
 if not len(v):return [key,'--']
 e=np.array([f.EvaluateFunction(x) for x in v])-(2. if key[0]=='C' else 1.6)
 i=e.argmin()
 return [key,round(e[i],2),*v[i].round(1).tolist()]
@lru_cache(None)
def colliders(a):
 data=installed(a);p=linkmeshes(data,40.)
 obs={i:Item(v) for i,v in p.items()};extra=fixtures(a)
 for v in extra.values():v.update(inv(J[0]))
 obs.update(extra)
 return {**{k:d['node'] for k,d in data.items()},**{k:0 for k in fixtures(a)}},obs
def mechanical(k,t,step=8.,ts=(0,),shift=None):
 a=k[0];nodes,obs=colliders(a)
 b=paper(a)[k];c=Item(t)
 j=nodes[k];parent=linkbase(k)
 worst={};zmin=1000;covering=[]
 for n in range(max(0,j-1),min(j+1,max(nodes.values()))+1):
  for ang in (seq(max(j,n),step) if n!=j else [0]):
   m=J[max(j,n)]@R('z',ang) if n!=j else np.eye(4)
   m=(inv(m) if n>j else m)@b['tr']
   for h in ts:
    m0=m@(T(0,0,h) if shift is None else shift(h));c.update(m0)
    if n==0:zmin=min(zmin,pts(J[0]@m0,t.vertices)[:,2].min())
    for ref,x in obs.items():
     if nodes[ref]!=n or k==ref:continue
     if c.lower(x)>1.2:continue
     val,pp=gap(c.o,x.o,True)
     val=0 if val<=0 else val
     if val>1.2:continue
     if ref in worst and worst[ref][0]<=val:continue
     if val<.0001:
      import fcl
      r=fcl.CollisionResult();fcl.collide(c.o,x.o,fcl.CollisionRequest(num_max_contacts=8,enable_contact=True),r)
      if r.contacts:pp=[np.mean([z.pos for z in r.contacts],axis=0)]
     q=pts(inv(m0),pp[0])
     worst[ref]=[round(val,3),int(ang),round(h,1),*q.round(1).tolist()]
 if zmin<5:worst['desk']=round(zmin,2)
 return {key:y for key,y in worst.items() if key!=parent or y[0]<.05}
def check(k,step):
 print(k,flush=True,end=' ')
 for d in pattern(k):
  s=wing(k,d);t=mesh(s,.016,.1)
  assert t.is_volume
  v=[wgap(t,k,key,r,step) for key,r in IDX[k[1:]]]
  print(d,v,mechanical(k,t,step),end=' ',flush=True)
 s=shroud(k);t=mesh(s)
 print(t.is_volume,len(t.faces),'%.1f'%s.Volume(),flush=True)
def batch(args,step=5):
 for k in args:
  try:check(k,step)
  except Exception as e:print(type(e).__name__,str(e)[:175],traceback.format_exc().splitlines()[-2][:100],flush=True)
if __name__=='__main__':
 batch(sys.argv[1:] or ['F03','F04','F22','F23','F32','F33','F42','F43','L43','F05','F13','F24','F25','F34','F35','F41','F52'])
