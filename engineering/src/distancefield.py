"""Link-wise swept cable clearance. Use the union of individual part stencils, never the XOR
of overlapping mechanical parts. A small grid and trilinear interpolation are used for route
finding, followed by an independent capsule-to-triangle narrow phase.
"""
import sys,time
from packet import *
from scipy.ndimage import distance_transform_edt, gaussian_filter
from numba import njit
from functools import lru_cache
from pathlib import Path
CELL=.60
W0=40.
def solid_vox(m,org,shape,h):
 from vtkmodules.vtkImagingStencil import vtkPolyDataToImageStencil
 from vtkmodules.vtkImagingStencil import vtkImageStencilToImage
 from vtkmodules.vtkCommonDataModel import vtkPolyData,vtkCellArray
 from vtkmodules.vtkCommonCore import vtkPoints
 from vtkmodules.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray,vtk_to_numpy
 pts=vtkPoints();pts.SetData(numpy_to_vtk(np.ascontiguousarray(m.vertices),deep=True))
 faces=vtkCellArray()
 faces.SetData(3,numpy_to_vtkIdTypeArray(np.ascontiguousarray(m.faces,dtype=np.int64).ravel(),deep=True))
 pd=vtkPolyData();pd.SetPoints(pts);pd.SetPolys(faces)
 st=vtkPolyDataToImageStencil()
 st.SetInputData(pd);st.SetOutputOrigin(*org);st.SetOutputSpacing(h,h,h)
 st.SetOutputWholeExtent(0,shape[0]-1,0,shape[1]-1,0,shape[2]-1)
 img=vtkImageStencilToImage();img.SetInputConnection(st.GetOutputPort());img.SetOutsideValue(0);img.SetInsideValue(1)
 img.SetOutputScalarTypeToUnsignedChar();img.Update()
 v=vtk_to_numpy(img.GetOutput().GetPointData().GetScalars()).reshape(shape,order='F').copy()
 return v.view(bool)
def envelope(members,h=CELL):
 lo,hi=np.stack([p.bounds for p in members]).transpose(1,0,2)
 lo=lo.min(axis=0);hi=hi.max(axis=0)
 org=(np.floor(lo/h)-14.37613)*h
 sh=np.ceil((hi-org)/h).astype(int)+15
 cube=np.zeros(sh,bool)
 for m in members:
  a,b=(m.bounds-org)/h
  a=np.floor(a).astype(int)-1;b=np.ceil(b).astype(int)+2
  piece=solid_vox(m,org+a*h,b-a,h)
  if m.volume>8 and abs(piece.sum()*h**3-m.volume)>.12*m.volume:
   print('grid tolerance',np.round([piece.sum()*h**3,m.volume],3),m.extents.round(2),flush=True)
  cube[tuple(map(slice,a,b))]|=piece
 outer=distance_transform_edt(~cube).astype('float32')
 inner=distance_transform_edt(cube).astype('float32')
 d=(outer-inner+np.where(cube,.5,-.5).astype('float32'))*h
 return org,gaussian_filter(d,sigma=.66)
def path(arm,node,key,w,h=CELL):
 import os
 folder=TMP/('sdfH' if os.environ.get('UH_OVERLAY')=='H' else 'sdf2');folder.mkdir(exist_ok=True)
 return folder/(arm+'_'+key+'_'+str(node)+'_w%d'%int(w if arm=='F' and node==5 else W0)+('_h%.2f'%h))
def generate(arm,key='final',w=W0,update=False,nodes=None):
 start=time.time()
 # Exclude only the plug that the cable leaves. The connector base and the
 # rest of the board remain. Always use installed hardware when available.
 data=installed(arm) if key=='final' and (cachepath(arm,'kit')/'manifest.json').exists() else read(arm,key)
 data.pop(arm+'PCB_socket3',None)
 parts=linkmeshes(data,w)
 for node in sorted({m['node'] for m in data.values()}):
  if nodes is not None and node not in nodes:continue
  p=path(arm,node,key,w)
  if not update and Path(str(p)+'.npy').is_file():continue
  members=[parts[k] for k in parts if data[k]['node']==node]
  org,d=envelope(members)
  np.save(str(p)+'.npy',d)
  save_json(str(p)+'.json',org)
  print(arm,node,d.shape,round(time.time()-start,1),flush=True)
  del d
@njit(cache=True)
def interp(x,t,grid,org,h,ds,gr):
 n0,n1,n2=grid.shape
 for k in range(len(x)):
  xx=(x[k,0]*t[0,0]+x[k,1]*t[0,1]+x[k,2]*t[0,2]+t[0,3]-org[0])/h
  yy=(x[k,0]*t[1,0]+x[k,1]*t[1,1]+x[k,2]*t[1,2]+t[1,3]-org[1])/h
  zz=(x[k,0]*t[2,0]+x[k,1]*t[2,1]+x[k,2]*t[2,2]+t[2,3]-org[2])/h
  if xx<0 or yy<0 or zz<0 or xx>=n0-1 or yy>=n1-1 or zz>=n2-1:continue
  a=int(xx);b=int(yy);c=int(zz)
  u=xx-a;v=yy-b;w=zz-c
  p=grid[a,b,c];q=grid[a+1,b,c];r=grid[a,b+1,c];s=grid[a+1,b+1,c]
  f=grid[a,b,c+1];g=grid[a+1,b,c+1];l=grid[a,b+1,c+1];m=grid[a+1,b+1,c+1]
  z0=(p*(1-u)+q*u)*(1-v)+(r*(1-u)+s*u)*v
  z1=(f*(1-u)+g*u)*(1-v)+(l*(1-u)+m*u)*v
  d=z0*(1-w)+z1*w
  if d<ds[k]:
   gx=(((q-p)*(1-v)+(s-r)*v)*(1-w)+((g-f)*(1-v)+(m-l)*v)*w)/h
   gy=(((r-p)*(1-u)+(s-q)*u)*(1-w)+((l-f)*(1-u)+(m-g)*u)*w)/h
   gz=(z1-z0)/h
   ds[k]=d
   for j in range(3):gr[k,j]=gx*t[0,j]+gy*t[1,j]+gz*t[2,j]
@lru_cache(None)
def read_grid(arm,node,key,w):
 p=path(arm,node,key,w)
 return np.load(str(p)+'.npy',mmap_mode='r'),np.array(text_json(str(p)+'.json'))
class Field:
 def __init__(self,arm,q,key='final',w=40,links=None):
  self.ns=fk(q);self.arm=arm;self.q=q
  self.pre=[]
  for i,n in enumerate(self.ns[:6 if arm=='F' else 7]):
   if links is None or i in links:
    self.pre.append((i,inv(n),*read_grid(arm,i,key,w)))
 def query(self,x,links=None,table=True):
  x=np.ascontiguousarray(x,dtype=float)
  if table:
   d=x[:,2].copy();g=np.zeros_like(x);g[:,2]=1.
  else:
   d=np.full(len(x),9999.);g=np.zeros_like(x)
  for i,t,v,o in self.pre:
   if links is None or i in links:interp(x,t,v,o,CELL,d,g)
  return d,g
if __name__=='__main__':
 for arm in sys.argv[1] if len(sys.argv)>1 else 'FL':generate(arm,update=True)
