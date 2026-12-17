"""Measure the final CAD tessellations at transverse branch sections, not the halfspan
of the cage.  Recenter on the inner radial polygon and reject outside-in first hits.
This is a high-density station screen. No global thickness bound is claimed."""
from pathlib import Path
import os,sys,json,csv,math
from grove import frame,unit,cc,np,tm,A
from sapwood import Branch,TMP
from scipy.interpolate import CubicSpline
from vtkmodules.vtkCommonCore import vtkPoints,reference
from vtkmodules.vtkCommonDataModel import vtkPolyData,vtkCellArray,vtkStaticCellLocator,vtkGenericCell
from vtkmodules.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray
from scipy.spatial import ConvexHull
from shapely import Polygon
DIR=Path('03_analysis/throats');DIR.mkdir(parents=True,exist_ok=True)
def get(k):
 import finish
 q=np.load(finish.fname(k).with_suffix('.tri.npz'))
 return tm.Trimesh(q['V'],q['F'],process=False)
def graphs(k):
 from finish import LINKS
 if k in LINKS:
  c=Branch(k,LINKS[k],.835)
  P,F=c.core()
  with np.load(TMP/'cages'/(k+LINKS[k]+'.npz')) as z: assert np.max(abs(z['P']-P))<1.e-6
  P=P[:,[0,2,1]]
  if k[1]=='3':P=P*[1.,-1.,-1.]+[0.,-20.,0.]
  return [(c.a,P,F)]
 if k in ('L51','F62R'):
  import leaf
  u=leaf.grip(None,'B') if k=='L51' else leaf.finger(None,'C')
  return [(a,*a.build()) for a in u]
 if k=='F60':
  import flower
  return flower.frame(None,'P')
 if k=='L00':
  import rootplate
  return [rootplate.flank(.917,True,True)]
 if k=='L10':
  import flower
  return flower.shoulder(None,'C')
 raise KeyError(k)
class Shot:
 def __init__(self,m):
  self.mesh=m
  self.normals=m.face_normals
  p=vtkPoints();p.SetData(numpy_to_vtk(np.array(m.vertices,'f8'),deep=True))
  c=vtkCellArray();n=len(m.faces)
  c.SetData(numpy_to_vtkIdTypeArray(np.arange(n+1,dtype='i8')*3,deep=True),numpy_to_vtkIdTypeArray(np.array(m.faces,'i8').ravel(),deep=True))
  d=vtkPolyData();d.SetPoints(p);d.SetPolys(c)
  self.loc=vtkStaticCellLocator()
  self.loc.SetDataSet(d);self.loc.BuildLocator()
  self.t=reference(0.);self.pt=[0.,0.,0.];self.pp=[0.,0.,0.];self.ix=reference(0);self.sub=reference(0);self.cell=vtkGenericCell()
 def many(self,ctr,directions,R=18.):
  end=ctr+directions*R
  vals=[];ids=[]
  for b in end:
   ok=self.loc.IntersectWithLine(ctr,b,1.e-8,self.t,self.pt,self.pp,self.sub,self.ix,self.cell)
   vals.append(float(self.t)*R if ok else R)
   ids.append(int(self.ix) if ok else -1)
  score=np.sum(self.normals[ids]*directions,axis=1)
  return A(vals),(score<-.001)&(A(ids)!=-1)
def circle(n):
 t=2*np.pi*np.arange(n)/n
 return np.stack([np.cos(t),np.sin(t)],axis=1)
def measure(q,center,axis,refine,n=96):
 orient=frame(axis)[1:]
 x=center.copy()
 for v in [circle(16),circle(32),circle(n)]:
  r,outer=q.many(x,v@orient)
  if np.sum(outer)>1:return None
  if len(v)==n:break
  lim=np.median(r)*1.54
  y=(v*np.minimum(r,lim)[:,None])
  d=A(Polygon(y).centroid.coords[0])
  x+=d@orient
 y=v*r[:,None];poly=Polygon(y)
 w=np.ptp(y@v[:n//2].T,axis=0)
 finite=np.all(r<17.995)
 return dict(d=float(w.min()),span=float(w.max()),area_mm2=poly.area,equivalent_d=np.sqrt(4*poly.area/np.pi),at=x.tolist(),normal=unit(axis).tolist(),gap=float(r.min()),inside_out=(not outer.any()),full_loop=bool(finite),axis=orient.tolist(),rim=y.tolist())
def curves(a,P,F):
 # Each ring of four corners has a reproducible centroid on the smoothed shell.
 # Smooth only the centreline used for aiming; every measurement is on the actual mesh.
 R=cc(P,F,True)
 for edge,ids in a.rings.items():
  mid=A([R[q].mean(axis=0) for q in ids])
  d=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(mid,axis=0),axis=1))]
  yield '/'.join(edge),CubicSpline(d/d[-1],mid),d[-1]
def analyse(k,n=96):
 q=Shot(get(k));sections=[];bad=[];nall=0;degree=[];paths={};worst=[]
 for i,(a,P,F) in enumerate(graphs(k)):
  degree.extend([len(x) for x in a.rays.values()])
  for edge,f,length in curves(a,P,F):
   line=str(i)+':'+edge;paths[line]=f(np.linspace(0.,1.,31)).tolist()
   valid=[]
   for t in np.linspace(.06,.94,max(7,round(length/.67)+1)):
    s=measure(q,f(t),f(t,1),False,n=n)
    nall+=1
    if s is None:
     bad.append([line,float(t),*f(t).tolist()]);continue
    s.update(line=line,t=t)
    valid.append(s)
   if valid:
    u=min(valid,key=lambda o:o['d'])
    worst.append(u.copy())
    for s in valid:
     del s['axis'],s['rim']
     sections.append(s)
 worst=sorted(worst,key=lambda x:x['d'])
 d=dict(part=k,sides='one flank reflected twice' if k in ('F60','L00') else 'full',junctions=sum(i>2 for i in degree),edges=len(paths),usable=len(worst),stations=nall,missed=bad,rays=n,minimum_mm=worst[0]['d'],minimum_area_mm2=min(s['area_mm2'] for s in sections),minima=worst,paths=paths)
 (DIR/(k+'.json')).write_text(json.dumps(d,indent=1),encoding='utf-8')
 with (DIR/(k+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f)
  w.writerow(['edge','t','caliper_min_mm','caliper_max_mm','area_mm2','equivalent_d_mm','cx','cy','cz','nx','ny','nz','first_exit_only','closed_within_18'])
  for s in sections:w.writerow([s['line'],s['t'],s['d'],s['span'],s['area_mm2'],s['equivalent_d'],*s['at'],*s['normal'],s['inside_out'],s['full_loop']])
 print(k,len(paths),len(worst),nall,len(bad),d['junctions'],round(d['minimum_mm'],3),round(d['minimum_area_mm2'],3),[(s['line'],round(s['d'],3),np.round(s['at'],1).tolist()) for s in worst[:3]],flush=True)
 return d
if __name__=='__main__':
 for k in sys.argv[1:] or ['F20','L20','F30','L30','L51','F62R','F60','L10','L00']:analyse(k)
