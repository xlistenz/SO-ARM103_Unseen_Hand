"""Optional regression check against a second build. Run in the initial build directory.
Example: python src/rebuild_compare.py other_run other_cache [initial_cache]
A clean rebuild can have different tessellation on the four lightened links.
"""
from pathlib import Path
import os,sys,json,zipfile,re,csv
import numpy as np
import vtk
from vtk.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray,vtk_to_numpy
def vtkdata(x,f=None):
 points=vtk.vtkPoints();points.SetData(numpy_to_vtk(np.ascontiguousarray(x,dtype='float64'),deep=True))
 pd=vtk.vtkPolyData();pd.SetPoints(points)
 if f is not None:
  polys=vtk.vtkCellArray();polys.SetData(numpy_to_vtkIdTypeArray(np.arange(0,3*len(f)+1,3,dtype='int64'),deep=True),
                              numpy_to_vtkIdTypeArray(np.ascontiguousarray(f,dtype='int64').ravel(),deep=True))
  pd.SetPolys(polys)
 return pd
def sample(q,t):
 # Sample all vertices, all face centroids and all edge midpoints, both directions.
 v,f=q
 x=np.vstack([v,v[f].mean(axis=1),((v[f]+v[np.roll(f,-1,axis=1)])*.5).reshape(-1,3)])
 distance=vtk.vtkImplicitPolyDataDistance()
 distance.SetInput(vtkdata(*t))
 m=vtk.vtkSampleImplicitFunctionFilter();m.SetInputData(vtkdata(x));m.SetImplicitFunction(distance)
 m.ComputeGradientsOff();m.Update()
 values=np.abs(vtk_to_numpy(m.GetOutput().GetPointData().GetScalars()))
 assert len(values)==len(x)
 return dict(samples=len(x),max_mm=float(np.max(values)),rms_mm=float(np.sqrt((values**2).mean())))
def get(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def check(other,cache,initial):
 folders=['F_final','L_final','Q_final','F_kit','L_kit'];counts={};variants={}
 for folder in folders:
  paths=[p/'packet'/folder for p in [initial,cache]]
  a,b=[get(p/'manifest.json') for p in paths]
  assert set(a)==set(b)
  identical=0
  for k in a:
   q,t=a[k],b[k]
   assert all(q[z]==t[z] for z in ['group','node','label'])
   assert np.allclose(q['tr'],t['tr'],atol=1.e-7,rtol=1.e-9)
   if 'box' in q:assert np.allclose(q['box'],t['box'],atol=1.e-6,rtol=1.e-9)
   arr=[]
   for p in paths:
    with np.load(p/(k+'.npz')) as z:arr.append((z['V'],z['F']))
   bounds=[np.stack([v.min(axis=0),v.max(axis=0)]) for v,f in arr]
   assert np.allclose(*bounds,atol=1.e-6,rtol=1.e-9)
   if all(np.array_equal(x,y) for x,y in zip(*arr)):
    identical+=1;continue
   delta=t['volume']-q['volume']
   d1,d2=sample(*arr),sample(*arr[::-1])
   variants[k]=dict(volume_change_mm3=delta,initial_faces=q['triangles'],second_faces=t['triangles'],initial_to_second=d1,second_to_initial=d2)
   print(k,delta,d1,d2,flush=True)
   assert abs(delta)<1 and max(d1['max_mm'],d2['max_mm'])<.05
  counts[folder]=dict(count=len(a),same_vertex_and_face_arrays=identical)
 results={}
 files=[p/'05_bambu' for p in [Path('.'),other]]
 r,s=[get(q/'roundtrip.json') for q in files]
 a,b=[get(q/'checked_project.json') for q in files]
 for rt,checked in zip((r,s),(a,b)):
  assert rt['reopen_and_slice']==rt['save']==rt['warning_count']==0
  assert checked['summary']['objects']==75 and checked['summary']['plates']==9
  assert checked['summary']['all_watertight'] and rt['all_layers_checked']
 assert len(a['objects'])==len(b['objects'])==75
 for x,y in zip(a['objects'],b['objects']):
  assert all(x[k]==y[k] for k in ['plate','part','settings'])
 with zipfile.ZipFile(initial/'final_studio/input.3mf') as z,zipfile.ZipFile(cache/'final_studio/input.3mf') as zz:
  assert set(z.namelist())==set(zz.namelist())
  dif=[name for name in z.namelist() if z.read(name)!=zz.read(name)]
  def clean(b):return re.sub(rb'face_count="\d+"',b'face_count="-"',b)
  assert clean(z.read('Metadata/model_settings.config'))==clean(zz.read('Metadata/model_settings.config'))
  assert all(n.startswith('3D/Objects/') or n=='Metadata/model_settings.config' for n in dif)
 for p in files:
  t=get(p/'mass_time.json')['totals']
  results[get(p/'roundtrip.json')['project_sha256']]=dict(warnings=0,totals=t)
 before=get(files[0]/'mass_time.json')['totals'];after=get(files[1]/'mass_time.json')['totals']
 delta={k:{z:after[k][z]-before[k][z] for z in ['net_g','plate_g','time_s']} for k in before}
 assert abs(delta['all']['plate_g'])<1 and abs(delta['all']['time_s'])<180
 report=dict(scope='Separate cache, rebuilt from 01_inputs and archived optimized SIMP fields and cable routes. Hardware and print models rebuilt without original BReps or meshes. Both saved main projects reopened and fully sliced with Bambu Studio. No physical printing. Solver and test runs are separately documented.',
  mesh_counts=counts,mesh_comparison='Indexed positions and triangles checked for equality, transforms to 1e-7 and bounds to 1e-6 mm plus relative tolerance 1e-9. Nonidentical meshes sampled at every vertex, triangle centroid and edge midpoint. Distance to closest triangle on opposite mesh. Not a continuous Hausdorff bound.',
  changed_meshes=variants,authoring_files_different=dif,identical_placement_and_slicing_options=True,projects=results,second_minus_first=delta)
 (Path('04_cad')/'rebuild_check.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
 print(counts,delta)
if __name__=='__main__':check(Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3] if len(sys.argv)>3 else os.environ.get('UH_TEMP','cache')))
