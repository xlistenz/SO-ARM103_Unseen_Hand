"""Removable PETG assembly and fitting tools stored on separate plates.
The ribbed face of T74 temporarily holds both racks in the inboard insertion position.
T82 gauges one nominal opening, independently calibrated after printing."""
from inspect_studio import *
from geom import box,solid,mesh,cz,bounds,go,prism
from gripper import RACK_SHIFT
from functools import lru_cache
from pathlib import Path
import shutil
import islands
NAME='UnseenHand_Assembly_Tools_X1C_PETG_v02.3mf'
JT=TMP/'jig_plate'
AT=D5/'tools'
for d in [JT,AT]:d.mkdir(exist_ok=True)
def rounded(x,y,w,h,z,Z,r):
 c=box(x-w*.5,x+w*.5,y-h*.5,y+h*.5,z,Z)
 return c.fillet(r,[e for e in c.Edges() if abs(e.Length()-(Z-z))<.001])
def digit(n,x,y,z,flip=1):
 # Deliberately simple 7-segment figures: no installed typeface dependency.
 bits={2:'abdeg',4:'bcfg',7:'abc',8:'abcdefg'}
 strokes={'a':(0,4,4.8,1.),'g':(0,0,4.8,1.),'d':(0,-4,4.8,1.),'b':(2,2,1.,4.),'c':(2,-2,1.,4.),'e':(-2,-2,1.,4.),'f':(-2,2,1.,4.)}
 for k in bits[n]:
  a,b,w,h=strokes[k]
  yield box(x+flip*a-w*.5,x+flip*a+w*.5,y+b-h*.5,y+b+h*.5,z-.12,z+.64)
@lru_cache(None)
def comb():
 # Printed on the broad front plane z=12. The other side faces the two racks.
 # Central grip aperture, two symmetric guide lands and 0.14 nominal jaw clearance.
 t=rounded(0,0,73.72,25.72,3.8,12.,2.)
 t=t.cut(rounded(0,0,13.5,18.4,3.,13.,4.6))
 for sign in [1,-1]:
  # right rack negative Y, shifted +0.84 during entry (the other is rotated 180 degrees)
  edge=11.-RACK_SHIFT
  inner=6.40-RACK_SHIFT
  body=rounded(21.,-(edge+.12+12.46)/2.,19.2,12.46-edge-.12,2.20,4.2,.43)
  stop=rounded(21.,-(inner-.12+3.20)/2.,19.2,inner-.12-3.20,2.20,4.2,.43)
  z=R('z',180.) if sign<0 else T(0,0,0)
  t=t.fuse(go(body,z),go(stop,z))
  # Recessed code on each side, as seen looking up the gripper from the open back.
  # The numerals are always read in the same orientation when the gauge is rotated 180.
  for a in list(digit(7,24.,5.7,3.8,-1))+list(digit(4,17.,5.7,3.8,-1)):
   t=t.cut(go(a,z))
 return solid(t.clean())
@lru_cache(None)
def gauge():
 s=rounded(0,0,82.,14.,0.,2.60,1.65)
 # Four symmetric windows let the 3.90 mm screw-head envelope pass at G.y=8.3.
 # A flip or 180 degree turn of this gauge must not cover screw 50.
 for x in [-25.50,25.50]:s=s.cut(rounded(x,0,21.,7.6,-1.,3.,3.55))
 for x in [-10.25,10.25]:
  for y in [-8.30,8.30]:s=s.cut(cz(8.00,x,y,-1.,3.1))
 for part in list(digit(8,-3.5,0.,1.98))+list(digit(2,3.5,0.,1.98)):s=s.cut(part)
 return solid(s.clean())
def make():
 name='T  74 assembly and 82 gauge'
 body=comb();scale=gauge()
 ls=[]
 target=Path('04_cad')/'assembly_tools';target.mkdir(exist_ok=True)
 for key,part,axis,y in [('T74 - Rack spacer',body,'-z',150.),('T82 - Opening gauge',scale,'z',105.)]:
  u=DIRS[axis];ptr=mesh(part).apply_transform(u);assert ptr.is_volume
  ptr.apply_translation(-np.r_[ptr.bounds.mean(0)[:2],ptr.bounds[0,2]])
  # Body datum is preserved in the neutral file. The plate generator re-centres the solid.
  part.exportStep(str(target/(key[:3]+'.step')))
  ptr.export(str(target/(key[:3]+'.stl')))
  print(key,bounds(part),part.Volume(),len(ptr.faces),flush=True)
  ls.append(dict(name=key,mesh=mesh(part).apply_transform(u),settings=profile('bearing',False),xy=(128.,y),source=u))
 from fitfork import sample,verify
 fs=[];report={}
 for code,xy in [('T20',(88.,128.)),('T40',(168.,128.))]:
  report[code]=verify(code)
  part,u=sample(code)
  m=mesh(part).apply_transform(u)
  fs.append(dict(name=code+' - '+('Lift fork trial' if code=='T20' else 'Wrist fork trial'),mesh=m,settings=profile('load',True,3.5 if code=='T40' else 0.),xy=xy,source=u))
  ptr=m.copy().apply_translation(-np.r_[m.bounds.mean(0)[:2],m.bounds[0,2]])
  ptr.export(str(target/(code+'.stl')))
  part.exportStep(str(target/(code+'.step')))
 save_json(target/'fork_trial.json',report)
 ps=[(name,ls),('T  Unpowered fork trials',fs)]
 plate_check(ps)
 st=pack(JT/'input.3mf',ps,title='Unseen Hand | optional temporary tools | PETG | v02')
 save_json(JT/'centers.json',st)
 save_json(JT/'titles.json',[q[0] for q in ps])
 studio(JT,'input.3mf',NAME,prefix='save')
 studio(JT,NAME,'sliced.3mf',0)
 audit(JT,'sliced.3mf',save_paths=True)
def review():
 names=text_json(JT/'titles.json')
 check(JT,NAME,True,names,(4,0),AT)
 slice_report(JT,True,NAME,AT,[],categories=[('tools',[1]),('fork_trials',[2])])
 islands.D5=AT;islands.review(JT)
 shutil.copyfile(JT/NAME,AT/NAME)
 assert digest(JT/NAME)==digest(AT/NAME)
if __name__=='__main__':
 if len(sys.argv)==1 or 'make' in sys.argv:make()
 if len(sys.argv)==1 or 'review' in sys.argv:review()
