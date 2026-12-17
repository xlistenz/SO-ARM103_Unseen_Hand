"""Rotation-minimising swept circles. One rational B-spline per lead.
Sections are carried by the minimal rotation that aligns adjacent tangents.
The surface passes through exact circles at the interpolation stations."""
import numpy as np
from scipy.interpolate import make_interp_spline
def frames(x,t=None):
 s=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(x,axis=0),axis=1))] if t is None else t
 sp=make_interp_spline(s,x)
 z=sp(s,1);z/=np.linalg.norm(z,axis=1)[:,None]
 u=np.zeros_like(z)
 vec=np.eye(3)[np.argmin(abs(z[0]))]
 u[0]=np.cross(z[0],vec);u[0]/=np.linalg.norm(u[0])
 # Bisector reflection avoids numerically unstable differences at inflections.
 for i in range(1,len(z)):
  w=z[i-1]+z[i];u[i]=u[i-1]-w*((2*u[i-1]@w)/(w@w))
  u[i]/=np.linalg.norm(u[i])
 v=np.cross(z,u)
 return u,v,z,s,sp
def odm_tube(x,r):
 import cadquery as cq
 from OCP.Geom import Geom_BSplineSurface
 from OCP.TColgp import TColgp_Array2OfPnt
 from OCP.TColStd import TColStd_Array2OfReal,TColStd_Array1OfReal,TColStd_Array1OfInteger
 from OCP.gp import gp_Pnt
 from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace
 u,v,_,ts,sp=frames(x)
 outer=np.array([[1.,0],[1,1],[0,1],[-1,1],[-1,0],[-1,-1],[0,-1],[1,-1],[1,0]])
 data=x[:,None,:]+r*(outer[None,:,0:1]*u[:,None,:]+outer[None,:,1:2]*v[:,None,:])
 model=make_interp_spline(ts,data)
 m=len(model.c)
 pos=TColgp_Array2OfPnt(1,9,1,m)
 weights=TColStd_Array2OfReal(1,9,1,m)
 for j,row in enumerate(model.c):
  for i,p in enumerate(row):
   pos.SetValue(i+1,j+1,gp_Pnt(*p));weights.SetValue(i+1,j+1,1. if i%2==0 else 2.**-.5)
 def reals(items):
  v=TColStd_Array1OfReal(1,len(items))
  for i,q in enumerate(items):v.SetValue(i+1,float(q))
  return v
 def ints(items):
  v=TColStd_Array1OfInteger(1,len(items))
  for i,q in enumerate(items):v.SetValue(i+1,int(q))
  return v
 ts_v,nv=np.unique(model.t,return_counts=True)
 surface=Geom_BSplineSurface(pos,weights,reals([0.,1.,2.,3.,4.]),reals(ts_v),ints([3,2,2,2,3]),ints(nv),2,3,False,False)
 side=cq.Face(BRepBuilderAPI_MakeFace(surface,1.e-6).Face())
 caps=[cq.Face.makeFromWires(cq.Wire.assembleEdges([e])) for e in side.Edges() if e.IsClosed()]
 assert len(caps)==2,len(caps)
 shell=cq.Shell.makeShell([side]+caps)
 solid=cq.Solid.makeSolid(shell)
 # Audit radius through interpolation including half-way stations.
 t=np.linspace(ts[0],ts[-1],len(x)*6)
 center=sp(t);samples=model(t)[:,::2,:]
 radii=np.linalg.norm(samples-center[:,None,:],axis=-1)
 error=np.max(abs(radii-r))
 nz=sp(t,1);nz/=np.linalg.norm(nz,axis=1)[:,None]
 axial=np.max(abs((nz[:,None,:]*(samples-center[:,None,:])).sum(-1)))
 assert error<.035 and axial<.065,(error,axial)
 return solid,dict(circle_radial_deviation_samples=error,square_end_deviation_samples=axial)
