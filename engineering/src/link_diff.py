"""Compare link shapes from independent rebuilds before Studio, in mm.
Compares every vertex to its nearest surface. For matching vertices the nearest
vertex is an upper bound. Else use incident faces on the target close to that
vertex. A subset of triangles gives a conservative upper bound on point gap.
An additional test samples all triangle centroids in both directions.
"""
from pathlib import Path
import os,sys,hashlib,json
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix
from trimesh.triangles import closest_point
def fit(pts,v,t):
 tree=cKDTree(v)
 d,ii=tree.query(pts)
 k=np.flatnonzero(d>1e-7)
 if len(k):
  adj=csr_matrix((np.ones(t.size,bool),(t.ravel(),np.repeat(np.arange(len(t)),3))),shape=(len(v),len(t)))
  nn=tree.query(pts[k],8)[1]
  for a in range(0,len(k),10000):
   sub=k[a:a+10000]
   row,col=adj[nn[a:a+10000].ravel()].nonzero()
   which=sub[row//8]
   q=pts[which]
   delta=np.linalg.norm(q-closest_point(v[t[col]],q),axis=1)
   np.minimum.at(d,which,delta)
  outliers=np.flatnonzero(d>1.e-5)
  if len(outliers):
   # The nearest triangle can be long and have no vertex near the sample.
   from vtkmodules.vtkCommonDataModel import vtkPolyData,vtkCellArray,vtkStaticCellLocator
   from vtkmodules.vtkCommonCore import vtkPoints,reference
   from vtkmodules.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray
   vertices=vtkPoints()
   vertices.SetData(numpy_to_vtk(np.ascontiguousarray(v,dtype=np.float64),deep=True))
   faces=vtkCellArray()
   faces.SetData(3,numpy_to_vtkIdTypeArray(np.ascontiguousarray(t,dtype=np.int64).ravel(),deep=True))
   mesh=vtkPolyData();mesh.SetPoints(vertices);mesh.SetPolys(faces)
   loc=vtkStaticCellLocator();loc.SetDataSet(mesh);loc.BuildLocator()
   close=[0.,0.,0.];cell=reference(0);subcell=reference(0);sq=reference(0.)
   for i in outliers:
    loc.FindClosestPoint(pts[i],close,cell,subcell,sq)
    d[i]=min(d[i],float(np.sqrt(sq.get())))
 return dict(n=len(d),max_mm=float(d.max()),rms_mm=float(np.sqrt(np.mean(d**2))),above_0_05mm=int((d>.05).sum()))
def data(p):
 with np.load(p) as z:return z['V'],z['F']
def volume(v,t):return np.einsum('ij,ij->',v[t[:,0]],np.cross(v[t[:,1]],v[t[:,2]]))/6
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main(a,b):
 report=dict(scope='Fresh generation of four main links and completed base parts. No cached result solids supplied to the rebuild. Vertex-to-face upper bounds, not a continuous surface guarantee. Small meshing differences may occur after BRep serialization.',parts={})
 for k in ['F20N','F30P','L20M','L30N','L00M','L10M','F40M','L40M','L51M','L60M','F60M','F62RM']:
  p,q=[path/(k+'.tri.npz') for path in (a,b)]
  if not (p.is_file() and q.is_file()):continue
  v,t=data(p);w,f=data(q)
  r=dict(original_sha256=sha(p),repeated_sha256=sha(q),volume_mm3=[volume(v,t),volume(w,f)],vertices=[len(v),len(w)],faces=[len(t),len(f)])
  if r['original_sha256']!=r['repeated_sha256']:
   r.update(original_to_repeat=fit(v,w,f),repeat_to_original=fit(w,v,t))
   # Sample centroids only for triangles whose matched vertex coordinates differ.
   for src,faces,dst,other,key in [(v,t,w,f,'forward'),(w,f,v,t,'reverse')]:
    d,i=cKDTree(dst).query(src)
    dirty=(d[faces]>1e-7).any(1)
    # Also detect a changed diagonal or winding in the tessellation.
    dirty|=cKDTree(dst[other].mean(axis=1)).query(src[faces].mean(axis=1))[0]>1e-7
    if dirty.any():r[key+'_centroids']=fit(src[faces[dirty]].mean(axis=1),dst,other)
  r['worst_mm']=max([0]+[f['max_mm'] for f in r.values() if isinstance(f,dict)])
  r['absolute_volume_change_mm3']=abs(np.diff(r['volume_mm3'])[0])
  r['within_tolerance']=bool(r['worst_mm']<.05 and r['absolute_volume_change_mm3']<1.)
  print(k,r['worst_mm'],r['absolute_volume_change_mm3'],flush=True)
  report['parts'][k]=r
 assert len(report['parts'])>=4
 report['passed']=all(r['within_tolerance'] for r in report['parts'].values())
 Path('04_cad/link_rebuild.json').write_text(json.dumps(report,indent=1),'utf-8')
 assert report['passed']
if __name__=='__main__':main(Path(os.environ['UH_TEMP'])/'cages',Path(sys.argv[1])/'cache/cages')
