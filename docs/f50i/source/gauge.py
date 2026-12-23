"""Optional fit coupon. Clip the real final STEP, keep all four recesses and the window.
CAM_TMP is an isolated work directory. No base attachment, never install on the robot.
"""
from carrier_specs import *
from solid import *
NAME='TEST_ONLY_F50I_B201_M2p5'
FN='Test_F50I_Camera'
def create():
 f=TMP/'F50I_seam.step'
 if not f.exists():f=D.parent/'cad/F50I_Orange_B201.step'
 solid=ensure(from_step(f),'released STEP')
 a=move(solid,inv(CAM)@T(0.,0.,.2))
 box=cq.Solid.makeBox(52,51,8,(-26,-24.3,-4.))
 coupon=ensure(a.intersect(box).clean(),'trial')
 b=coupon.BoundingBox()
 print('local bounds',[b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax],flush=True)
 assert abs(b.zmin-BACK)<.001 and abs(b.zmax-FACE)<.001
 g=move(coupon,CAM)
 mesh=export(g,TMP/FN,.012,.109)
 assert mesh.is_volume and mesh.body_count==1
 m=mesh.apply_transform(R('x',-ANGLE))
 m.apply_translation(np.r_[-m.bounds.mean(0)[:2],-m.bounds[0,2]])
 m.export(str(TMP/(NAME+'.stl')))
def make():
 import slicing as sl
 sl.NAMES[0]=NAME
 original=sl.stamp
 def stamp(src,dst,title):
  from pathlib import Path
  import zipfile, re
  q=Path(dst).with_suffix('.nominal.3mf')
  original(src,q,'SO-ARM103 F50I | TEST ONLY | B201 screw and plug fit')
  with zipfile.ZipFile(q) as z,zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED,compresslevel=4)as zz:
   for name in z.namelist():
    buf=z.read(name)
    if name=='3D/3dmodel.model':
     buf=re.sub(r'(<metadata name="Description">).*?(</metadata>)',lambda x:x.group(1)+'TEST ONLY. F50I camera fit, 38 mm B201, two M2.5 x 9 standoffs. Not an arm part. X1C PETG 0.4 textured PEI.'+x.group(2),buf.decode(),flags=re.S).encode()
    zz.writestr(name,buf)
 sl.stamp=stamp
 sl.build(0,FN,'trial_fit',.16,True)
 from toolpaths import model
 model('trial_fit')
if __name__=='__main__':
 for part in sys.argv[1:]:
  if part=='make':make()
  elif part=='cut':create()
  else:raise ValueError(part)
