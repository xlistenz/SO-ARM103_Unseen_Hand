"""Exact separation bounds of adjacent links + reference flexible routes and gripper.
All axes are expressed in the SO-ARM103 gripper G frame unless otherwise indicated.
No whole-arm swept workspace, contact, wiring dynamics or lens calibration is claimed.
"""
from camera import *
from scipy.spatial import ConvexHull
import time
def examplepath(t):
 from scipy.interpolate import BPoly
 ctrl=np.array([[-19.715,35.92,-38.1],[-19.715,43.92,-38.1],[-22.715,50.1949348,-41.1564275],[-16.12329,64.5872488,-33.5865367],[-6.5588944,60.8620128,-25.9507603],cam_pt(-2.9,-5.71,-1.08)])
 b=BPoly(ctrl[:,None,:],[0.,1.])
 v=b(t);dv=b(t,1);ddv=b(t,2)
 rad=np.linalg.norm(dv,axis=1)**3/np.maximum(1.e-10,np.linalg.norm(np.cross(dv,ddv),axis=1))
 return v,rad
def rear_route():
 # EXAMPLE only. The actual plug, lead and radius require a physical check.
 p=examplepath(np.linspace(0,1,390))[0]
 seg=np.vstack([np.linspace([-19.715,2.68,-38.10],p[0],128)[:-1],p])
 end=pts(inv(CAM),seg[-1])
 plug=cube([end[0],end[1]-4.2,end[2]-2.25],[end[0]+11.5,end[1]+4.2,SEAT]).apply_transform(CAM)
 return seg,plug
def bank(key):
 a=np.load(P/('02_mechanism/routes/bank/F_'+key+'_d5.npz'))
 return a['a'],a['p']
def distance_to_mesh(m,X,maxdist=14.):
 from vtkmodules.vtkCommonDataModel import vtkPolyData,vtkCellArray
 from vtkmodules.vtkCommonCore import vtkPoints,vtkDoubleArray
 from vtkmodules.vtkFiltersCore import vtkImplicitPolyDataDistance
 from vtkmodules.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray,vtk_to_numpy
 poly=vtkPolyData();points=vtkPoints()
 points.SetData(numpy_to_vtk(np.ascontiguousarray(m.vertices,dtype='float64'),deep=True))
 faces=vtkCellArray()
 faces.SetData(numpy_to_vtkIdTypeArray(np.arange(len(m.faces)+1,dtype='int64')*3,deep=True),numpy_to_vtkIdTypeArray(np.ascontiguousarray(m.faces.ravel(),dtype='int64'),deep=True))
 poly.SetPoints(points);poly.SetPolys(faces)
 imp=vtkImplicitPolyDataDistance();imp.SetInput(poly)
 cm=(np.maximum(m.bounds[0]-X,0)+np.maximum(X-m.bounds[1],0))
 good=(np.einsum('ij,ij->i',cm,cm)<maxdist**2)
 result=np.full(len(X),float(maxdist))
 if good.any():
  q=numpy_to_vtk(np.ascontiguousarray(X[good],dtype='float64'),deep=True)
  dat=vtkDoubleArray()
  try:
   imp.EvaluateFunction(q,dat);result[good]=vtk_to_numpy(dat).ravel()
  except TypeError:
   result[good]=[imp.EvaluateFunction(pt)for pt in X[good]]
 return result
def cable_screen(paths,rad,stuff):
 # Distance to a point set with continuous piecewise-linear bound, including between nodes.
 md=1.e5;key='';n=0
 x=paths.reshape(-1,3)
 for name,m in stuff.items():
  ds=distance_to_mesh(m,x,min(28.,md+.01));i=int(ds.argmin())
  if ds[i]<md:md=float(ds[i]);key=name;n=i
 span=float(np.linalg.norm(np.diff(paths,axis=-2),axis=-1).max())
 lb=np.sqrt(max(0.,md**2-(span*.5)**2))-rad if md>0 else md-rad
 return dict(radius_mm=rad,max_chord_mm=span,node_distance_capped_28mm=md,clearance_lower_mm=lb,closest=key,linear_index=n,near_G=x[n].tolist(),samples=len(x))
def support_lower(pb):
 # +Y4 expressed in frame 3 = [cos(q4), sin(q4), 0]. The arc is closed.
 a,b=np.deg2rad([-83.,84.])
 p=pb[ConvexHull(pb[:,:2]).vertices,:2]
 phi=np.arctan2(-p[:,1],-p[:,0])
 mid=(phi>=a)&(phi<=b)
 ends=np.min(p@np.array([[np.cos(a),np.cos(b)],[np.sin(a),np.sin(b)]]))
 return float(min(ends, np.min(-np.linalg.norm(p[mid],axis=1),initial=np.inf)))
def lower_sample(J4,qs,pp):
 xy=pp[:,:,:2]-J4[:2,3]
 ang=np.deg2rad(qs)
 return np.min(np.cos(ang)[:,None]*xy[:,:,0]+np.sin(ang)[:,None]*xy[:,:,1])
def witness(parts,model):
 t=time.monotonic()
 ray=load_fk();import frames
 J=frames.J
 seg,plug=rear_route();b0={**parts,**model}
 out={}
 # The axial projections are invariant under J5 roll, no angular sampling needed.
 A5=J[5]@G
 xmax=min(m.bounds[0,2] for m in b0.values())
 xport=min(xmax,plug.bounds[0,2],seg[:,2].min()-2.)
 f=[];w=[]
 for g,e in mp['meshes'].items():
  if e['link']=='lower_arm_link':f.append(support_lower(imesh(g).vertices-J[4][:3,3]))
  if e['link']=='wrist_link':w.append(float(imesh(g).bounds[0,1]))
 for name,d in [('housing',xmax),('incl_example_plug_and_tail',xport)]:
  lim=A5[1,3]-d
  out[name]=dict(Y4_max=lim,wrist_min_bound_mm=min(w)-lim,forearm_min_bound_mm=min(f)-lim)
 print('continuous J4, J5 gaps',out,round(time.monotonic()-t,1),flush=True)
 tail=out['incl_example_plug_and_tail']['Y4_max']
 for name in ['C45','56a','45a','45b']:
  qs,pp=bank(name)
  out[name]=dict(sampled_bound_mm=lower_sample(J[4],qs,pp)-tail-(2 if name[0]=='C' else 1.6),q4_samples=len(qs))
 for name in ['C56','56b']:
  qs,pp=bank(name)
  local=np.stack([pts(inv(J[5]@R('z',q)@G),p)for q,p in zip(qs,pp)])
  if name=='56b':
   local=np.concatenate([local,np.repeat(np.r_[4.95,14.,-45.][None,None,:],len(local),0)],axis=1)
  out[name]=cable_screen(local,2. if name=='C56' else 1.60,{**b0,'plug':plug})
  out[name].update(q5_samples=len(qs),Q5_at_near=qs[out[name]['linear_index']//local.shape[1]])
  print(name,out[name],round(time.monotonic()-t,1),flush=True)
 out['plug_gap']=gaps({'plug':plug},{**parts,**bodies()})
 out['CG52_tail']=cable_screen(seg,2.,b0)
 out['tail_details']=dict(example_only=True,sample_min_R_mm=examplepath(np.linspace(0,1,5001))[1].min(),wire_after_F52_mm=float(np.linalg.norm(np.diff(seg,axis=0),axis=1).sum()-(35.92-seg[0,1])),port_end_local=pts(inv(CAM),seg[-1]),port_bounds_G=plug.bounds)
 print('lead',out['CG52_tail'],out['tail_details'],flush=True)
 # Bundle unit vectors and sampled paths, helpful also for the CAD viewer.
 save(TMP/'lead_example.json',dict(xyz=seg))
 save(TMP/'motion.json',out);return out
