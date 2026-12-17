"""Removable PETG test masses for the desktop transfer trial. No additional fasteners.
A single inset bar denotes B1, a pair denotes B2. Actual mass must be measured."""
from inspect_studio import *
from geom import box,solid,mesh,cz,bounds,go,prism
from pathlib import Path
import shutil
import islands
from functools import lru_cache
NAME='UnseenHand_Test_Blocks_X1C_PETG_v02.3mf'
ST=TMP/'blocks'
OUTP=D5/'blocks'
CAD=Path('04_cad/blocks')
BREF='03_analysis/blocks'
def rounded(x,y,w,h,z0,z1,r):
 s=box(x-w*.5,x+w*.5,y-h*.5,y+h*.5,z0,z1)
 return s.fillet(r,[e for e in s.Edges() if abs(e.Length()-(z1-z0))<.001])
@lru_cache(None)
def block(code):
 # Printed flat on the 40 x 64 mm face. Unbroken parallel grasping lands x=+-20.
 s=rounded(0,0,40.,64.,0.,34.,3.2)
 assert code in ['B1','B2']
 for dx in ([0.] if code=='B1' else [-4.8,4.8]):
  s=s.cut(rounded(dx,0,6.4,22.,33.,35.,3.15))
 for sig in [-1,1]:
  s=s.cut(rounded(0,sig*24.,1.6,13.,33.4,35.,.75))
  s=s.cut(rounded(sig*14.8,0,7.4,1.6,33.4,35.,.75))
 s=solid(s.clean())
 assert s.isValid() and np.allclose(bounds(s),[[-20,-32,0],[20,32,34]])
 return s
def make(level=36.5,full=100):
 for d in [CAD,ST,OUTP]:d.mkdir(exist_ok=True,parents=True)
 ps=[]
 for code,density,mode,tag in [('B1',level,'gyroid','Light'),('B2',full,'zig-zag','Heavy')]:
  key=code+' - '+tag+' check block'
  part=block(code)
  ptr=mesh(part);assert ptr.is_volume
  assert abs(ptr.volume/part.Volume()-1)<.0001
  part.exportStep(str(CAD/(code+'.step')))
  ptr.export(str(CAD/(code+'.stl')))
  print(key,bounds(part),part.Volume(),len(ptr.faces),density,flush=True)
  settings=profile('fixed',False,0.,sparse_infill_density=('%g'%density)+'%',sparse_infill_pattern=mode,seam_position='back',
      internal_solid_infill_speed='50,50',sparse_infill_speed='55,55')
  ps.append((code+'   '+tag+' test block',[dict(name=key,mesh=ptr,settings=settings,xy=(128.,128.),source=np.eye(4))]))
 plate_check(ps)
 poses=pack(ST/'input.3mf',ps,title='Unseen Hand | trial blocks | PETG | v02')
 save_json(ST/'centers.json',poses)
 save_json(ST/'titles.json',[q[0] for q in ps])
 studio(ST,'input.3mf',NAME,prefix='save')
 studio(ST,NAME,'sliced.3mf',0)
 audit(ST,'sliced.3mf',save_paths=True)
def review():
 names=text_json(ST/'titles.json')
 check(ST,NAME,True,names,(2,0),OUTP)
 slice_report(ST,True,NAME,OUTP,[2],categories=[('light',[1]),('heavy',[2])])
 islands.D5=OUTP;islands.review(ST)
 shutil.copyfile(ST/NAME,OUTP/NAME)
 assert digest(ST/NAME)==digest(OUTP/NAME)
if __name__=='__main__':
 if len(sys.argv)==1 or 'make' in sys.argv:make(*[float(v) for v in sys.argv[2:] if v!='review'])
 if len(sys.argv)==1 or 'review' in sys.argv:review()
