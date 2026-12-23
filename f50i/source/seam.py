"""Repair the trimmed periodic edge parameter range for downstream STEP integration."""
from solid import *
from OCP.BRepFeat import BRepFeat_SplitShape
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepTools import BRepTools
import time
def split(s,dynamic=False):
 faces=s.Faces()
 ext=[f for f in faces if f.geomType()=='EXTRUSION' and f.Center().y>39]
 f=max(ext,key=lambda v:v.Area())
 top=BRepAdaptor_Surface(f.wrapped)
 print('rim',np.round(f.Center().toTuple(),3),f.Area(),np.round(BRepTools.UVBounds_s(f.wrapped),4),flush=True)
 for e in f.Edges():
  if e.Length()>40:print(e.geomType(),np.round(e.Center().toTuple(),2),e.Length(),flush=True)
 cutface=cq.Face.makePlane(300,300,(0,0,0),(1,0,0))
 from OCP.BRepAlgoAPI import BRepAlgoAPI_Section
 op=BRepAlgoAPI_Section(f.wrapped,cutface.wrapped,False)
 op.ComputePCurveOn1(True);op.Approximation(True);op.Build()
 line=cq.Shape.cast(op.Shape())
 edges=line.Edges();print('edges',[(e.Length(),e.Center().toTuple())for e in edges],flush=True)
 assert len(edges)==1
 sub=BRepFeat_SplitShape(s.wrapped);sub.Add(edges[0].wrapped,f.wrapped);sub.Build()
 assert sub.IsDone()
 a=cq.Shape.cast(sub.Shape())
 print('split',a.isValid(),len(a.Faces()),len(a.Solids()),a.Volume(),flush=True)
 return ensure(a,'seam')
def run(k):
 s=from_step(TMP/(k+'.step'));t=time.time()
 out=TMP/(k+'_seam.step')
 q=split(s);q.exportStep(str(out),write_pcurves=True,precision_mode=1)
 a=ensure(from_step(out),'reloaded')
 print('new shape',len(a.Faces()),a.Volume(),time.time()-t,flush=True)
 for tol in [.00005,.000001]:
  g=GProp_GProps()
  e=BRepGProp.VolumePropertiesGK_s(a.wrapped,g,tol,True,True,False,False)
  print('GK',tol,g.Mass(),e,time.time()-t,flush=True)
if __name__=='__main__':run(sys.argv[1])
