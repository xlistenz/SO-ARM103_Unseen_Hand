"""Tetrahedral verification meshes from exact OCCT boundaries, not the SIMP grid."""
from pathlib import Path
import numpy as np,sys,time,os
import gmsh
from frames import TMP
DIR=TMP/'tet';DIR.mkdir(exist_ok=True)
def shape(fname,size,verbose=False,tag='',refine=False,retry=0):
 name=Path(fname).stem+tag+'_'+str(size)
 log=DIR/(name+'.log')
 def echo(*s):print(name,*s,flush=True)
 t=time.time();gmsh.initialize([],readConfigFiles=False,run=False)
 g=gmsh.model;op=gmsh.option
 for k,v in {
  'General.Terminal':int(verbose),'General.NumThreads':2,'Mesh.MaxNumThreads3D':1,
  'Mesh.MeshSizeExtendFromBoundary':0,'Mesh.MeshSizeFromPoints':0,
  'Mesh.MeshSizeFromCurvature':10,'Mesh.MinimumCirclePoints':10,'Mesh.MeshSizeMin':min(.65,size*.4),'Mesh.MeshSizeMax':size,
  'Mesh.ElementOrder':1,'Mesh.Algorithm':6,'Mesh.Algorithm3D':1,'Mesh.Optimize':1,
  'Mesh.OptimizeThreshold':.30,'Mesh.Smoothing':2,'Mesh.SaveAll':1}.items():
  op.setNumber(k,v)
 gmsh.logger.start()
 if retry:
  op.setNumber('Mesh.Algorithm',5 if retry==1 else 6)
  op.setNumber('Mesh.MeshSizeFromCurvature',[10,15,20,24][retry])
  op.setNumber('Mesh.MeshSizeMin',min(size*.20,.35))
  op.setNumber('Mesh.MeshSizeMax',size*(1-.023*retry))
  op.setNumber('Mesh.MinimumCurveNodes',2 if retry==1 else 3)
  op.setNumber('Mesh.RandomSeed',10+retry)
 try:
  g.add('link')
  vol=g.occ.importShapes(str(fname))
  g.occ.synchronize()
  echo('import',len(vol),len(g.getEntities(2)),round(time.time()-t,3),'attempt',retry)
  assert len(vol)==1 and vol[0][0]==3,vol
  m=g.mesh;m.generate(3)
  echo('generated',round(time.time()-t,3))
  if refine:m.refine()
  ids,coord,_=m.getNodes()
  xyz=coord.reshape((-1,3))
  typ,els,nn=m.getElements(3)
  assert len(typ)==1 and typ[0]==4,typ
  map=np.full(int(ids.max())+1,-1,dtype=np.int32);map[ids]=np.arange(len(ids))
  tet=map[nn[0].reshape(-1,4)]
  sel,tet=np.unique(tet,return_inverse=True)
  tet=tet.reshape(-1,4).astype('int32');xyz=xyz[sel]
  d=xyz[tet[:,1:]]-xyz[tet[:,:1]]
  v=np.linalg.det(d)/6.
  assert np.min(v)>0.
  quality=m.getElementQualities(els[0],"minSICN")
  np.savez_compressed(DIR/(name+'.npz'),xyz=xyz,tet=tet,vol=v,quality=quality,retry=retry)
  echo(len(xyz),len(tet),round(v.sum(),2),'quality',np.round(np.percentile(quality,[0,1,50]),4),'t',round(time.time()-t,3))
 finally:
  lines=gmsh.logger.get();log.write_text('\n'.join(lines),encoding='utf8')
  issues=[l for l in lines if 'Error:' in l or 'Warning:' in l];print(issues[-4:],flush=True)
  gmsh.logger.stop();gmsh.finalize()
def remesh(key,size):
 for retry in range(4):
  try:
   shape(TMP/'links'/(key+'.brep'),size,retry=retry)
   return True
  except Exception as e:print('attempt',key,retry,'failed',str(e),flush=True)
 print('FAILED',key,size,flush=True)
 return False
if __name__=='__main__':
 ok=[remesh(key,float(sys.argv[1])) for key in sys.argv[2:]]
 assert all(ok)
