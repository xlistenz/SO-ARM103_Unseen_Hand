"""Screen all installed links and fittings for disconnected shells, rib ends and local gaps. mm."""
import numpy as np, trimesh as tm, json,sys,hashlib
from pathlib import Path
from scipy import ndimage as ndi
from skimage.morphology import skeletonize
from vtkmodules.vtkIOGeometry import vtkSTLReader
from vtkmodules.vtkImagingStencil import vtkPolyDataToImageStencil, vtkImageStencilToImage
from vtkmodules.util.numpy_support import vtk_to_numpy
PACK=Path(__file__).resolve().parents[1]
P=PACK.parents[1]/'engineering'
D=Path.cwd()
def volume(fn,m,pitch):
 reader=vtkSTLReader();reader.SetFileName(str(fn.resolve()));reader.Update()
 low=m.bounds[0]-pitch*2.31
 size=np.ceil(m.extents/pitch).astype(int)+6
 vf=vtkPolyDataToImageStencil();vf.SetInputConnection(reader.GetOutputPort())
 vf.SetOutputOrigin(*low);vf.SetOutputSpacing(*([pitch]*3))
 vf.SetOutputWholeExtent(0,int(size[0]-1),0,int(size[1]-1),0,int(size[2]-1))
 s=vtkImageStencilToImage();s.SetInputConnection(vf.GetOutputPort())
 s.SetInsideValue(1);s.SetOutsideValue(0);s.SetOutputScalarTypeToUnsignedChar();s.Update()
 x=vtk_to_numpy(s.GetOutput().GetPointData().GetScalars()).reshape(tuple(size[::-1])).transpose(2,1,0).copy()
 assert .82 < x.sum()*pitch**3/m.volume < 1.18, (fn,pitch,x.sum(),m.volume)
 return low,x
def ends(fn,m,pitch):
 low,x=volume(fn,m,pitch)
 a=skeletonize(x>0,method='lee')
 n=ndi.convolve(a.astype(np.uint8),np.ones((3,3,3),np.uint8),mode='constant')*a
 tips=np.argwhere(n==2)
 length=[]
 for t in tips:
  v=t;last=t
  while n[tuple(v)]<4:
   r=np.argwhere(a[tuple(slice(i-1,i+2) for i in v)])+v-1
   c=r[(r!=last).any(axis=1)&(r!=v).any(axis=1)]
   if len(c)==0:break
   last,v=v,c[0]
   if np.linalg.norm(v-t)>50/pitch:break
  h=np.linalg.norm(v-t)*pitch
  if h>=1.5:length.append([round(float(h),2),*(low+t*pitch).round(2).tolist()])
 return dict(pitch=pitch,count=len(tips),long=sorted(length,reverse=True))
def planes(m):
 # Coplanar end faces. Probe perpendicular to each exposed cap facing another surface.
 import scipy.sparse as sp
 a=m.face_adjacency
 normal=m.face_normals
 same=(np.einsum('ij,ij->i',normal[a[:,0]],normal[a[:,1]])>1-5.e-9)
 u=a[same]
 n,labels=sp.csgraph.connected_components(sp.coo_matrix((np.ones(len(u)),u.T),shape=(len(normal),)*2),directed=False)
 areas=m.area_faces
 sums=np.bincount(labels,weights=areas)
 order=labels.argsort();ii=np.r_[0,np.cumsum(np.bincount(labels))]
 centers=[];directions=[];aa=[]
 for j in np.flatnonzero((sums>1.2)&(sums<190)&(np.diff(ii)>=3)):
  w=order[ii[j]:ii[j+1]]
  b=m.triangles[w]
  c=np.average(b.mean(1),weights=areas[w],axis=0)
  if ((b.reshape(-1,3)-c)**2).sum(axis=1).max()>2.6*sums[j]:continue
  area=sums[j];d=normal[w[np.argmax(areas[w])]]
  if np.max(np.abs((b-c)@d))>.015:continue
  centers.append(c);directions.append(d);aa.append(area)
 if not centers:return []
 centers=np.array(centers);directions=np.array(directions)
 # only keep real material tips (including edge-boundary faces), not the void in an annulus
 hit,ri,ti=m.ray.intersects_location(centers+directions*.001,directions,multiple_hits=True)
 if len(hit)==0:return []
 distance=np.full(len(centers),np.inf)
 facing=(normal[ti]*directions[ri]).sum(1)<-.28
 np.minimum.at(distance,ri[facing],np.linalg.norm(hit[facing]-centers[ri[facing]],axis=1))
 candidates=np.flatnonzero((distance>.025)&(distance<18))
 if not len(candidates):return []
 test=candidates[m.contains(centers[candidates]-.22*directions[candidates])]
 return [dict(center=centers[j].round(3).tolist(),axis=directions[j].round(3).tolist(),area=round(float(aa[j]),2),gap=round(float(distance[j]),3)) for j in test]
def main():
 data={}
 vals=json.loads((P/'04_cad/validation_parts.json').read_bytes())
 jobs={r['id']:P/r['stl'] for r in vals if r['id'][0] in 'LF'}
 assert len(jobs)==56
 tag=sys.argv[1] if len(sys.argv)>1 else 'old'
 if tag!='old':
  jobs.update({f.name.split()[0]:f for f in (PACK/'cad').glob('*.stl')})
 cache={}
 for key,fn in sorted(jobs.items(),key=lambda row:(not row[0].endswith('10'),row[0])):
  sha=hashlib.sha256(fn.read_bytes()).hexdigest()
  if sha in cache:
   data[key]=data[cache[sha]]
   print(key,'matches',cache[sha]);continue
  m=tm.load_mesh(str(fn))
  assert m.is_volume and m.body_count==1,(key,m.body_count)
  ends1=ends(fn,m,.38)
  end2=ends(fn,m,.5)
  pairs=planes(m)
  report=dict(sha256=sha,solids=m.body_count,closed=m.is_watertight,faces=len(m.faces),volume=round(float(m.volume),3),ends=[ends1,end2],planes=pairs)
  cache[sha]=key;data[key]=report
  print(key,len(ends1['long']),len(end2['long']),len(pairs),ends1['long'][:2])
  (D/(tag+'_progress.json')).write_text(json.dumps(data,indent=1))
 (D/(tag+'_audit.json')).write_text(json.dumps(dict(sorted(data.items())),indent=1))
if __name__=='__main__':main()
