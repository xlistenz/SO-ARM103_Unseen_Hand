"""Cache hardware assembly bodies, preserving STEP coordinates (mm), including names and transforms."""
import os,json,sys,time
from pathlib import Path
import cadquery as cq
import numpy as np
from OCP.BRepBndLib import BRepBndLib
from OCP.Bnd import Bnd_Box
TMP=Path(os.environ.get('UH_TEMP','cache'))
D=Path('01_inputs')
def mat(l):
 t=l.wrapped.Transformation()
 return np.array([[t.Value(i,j) for j in range(1,5)] for i in range(1,4)]+[[0,0,0,1.]])
def bounds(s):
 bb=Bnd_Box()
 BRepBndLib.AddOptimal_s(s.wrapped,bb,False,False)
 return np.array(bb.Get()).reshape(2,3).round(5)
def pp(s):
 bb=bounds(s)
 return '%.1f '%s.Volume()+str(bb[0].round(2))+' / '+str(bb[1].round(2))+'   '+str(np.diff(bb,axis=0)[0].round(2))
def read(f):
 ss=cq.importers.importStep(str(f)).solids().vals()
 return ss[0] if len(ss)==1 else cq.Compound.makeCompound(ss)
def readtree(path,occurrence=False):
 from OCP.STEPCAFControl import STEPCAFControl_Reader
 from OCP.XCAFDoc import XCAFDoc_DocumentTool
 from OCP.TDocStd import TDocStd_Document
 from OCP.TCollection import TCollection_ExtendedString
 from OCP.TDF import TDF_LabelSequence,TDF_Label
 from cadquery.occ_impl.importers.assembly import _get_name
 doc=TDocStd_Document(TCollection_ExtendedString('BinXCAF'))
 r=STEPCAFControl_Reader();r.SetNameMode(True);r.ReadFile(str(path));r.Transfer(doc)
 st=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
 roots=TDF_LabelSequence();st.GetFreeShapes(roots)
 def branch(a,pl,base):
  loc=pl
  refname=None
  if st.IsReference_s(a):
   if occurrence:refname=_get_name(a)
   loc=pl*cq.Location(st.GetLocation_s(a))
   ref=TDF_Label();st.GetReferredShape_s(a,ref);a=ref
  name=base+'/'+str(refname if refname and not st.IsAssembly_s(a) else _get_name(a))
  if st.IsAssembly_s(a):
   seq=TDF_LabelSequence();st.GetComponents_s(a,seq)
   for j in range(1,seq.Length()+1):yield from branch(seq.Value(j),loc,name)
  else:yield cq.Shape.cast(st.GetShape_s(a)),name,loc,None
 for i in range(1,roots.Length()+1):yield from branch(roots.Value(i),cq.Location(),'')
def writeassy(k):
 p=TMP/k;p.mkdir(parents=True,exist_ok=True)
 data={}
 for f in sorted((D/k).glob('*.step')):
  assy=f.stat().st_size>10**7
  print(f,flush=True)
  if not assy:
   shape=read(f);key=f.stem
   print(' #',key,len(shape.Solids()),pp(shape),flush=True)
   shape.exportBrep(str(p/(key+'.brep')))
   data[key]={'vol':shape.Volume(),'bb':bounds(shape).tolist(),'loc':mat(shape.location()).tolist()}
  else:
   a=readtree(f)
   for i,(s,name,loc,color) in enumerate(a):
    placed=s.moved(loc)
    if not placed.Solids():continue
    bb=bounds(placed);vol=placed.Volume()
    if vol<4:continue
    key=f'p{i:03}'
    if vol>130:print(key,name[-70:],len(placed.Solids()),pp(placed),flush=True)
    placed.exportBrep(str(p/(key+'.brep')))
    data[key]={'name':name,'vol':vol,'bb':bb.tolist(),'loc':mat(placed.location()).tolist(),'aloc':mat(loc).tolist(),'n':len(placed.Solids())}
 (p/'index.json').write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf-8')
def body(k,key):return cq.Shape.importBrep(str(TMP/str(k)/(key+'.brep')))
def index(k):return json.loads((TMP/str(k)/'index.json').read_text(encoding='utf-8'))
if __name__=='__main__':
 for k in sys.argv[1:] or ['101','102']:writeassy(k)
