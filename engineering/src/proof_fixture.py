"""Optional unpowered F61 witness fixture. Not an installed robot part.
Bench coordinates mm. Looking at the front of the horn, +X right, +Y up, +Z toward observer.
One kit clamp, one loose horn, a separately printed witness and previously weighed B blocks.
"""
from inspect_studio import *
from geom import box,solid,mesh,cz,cy,bounds,go,prism,cq
from functools import lru_cache
from gripper import pinion,cone,RPD
from inspect_studio import check as check_arch
from servo import horn
from blocks import block
import islands,project_settings,shutil
from pathlib import Path
NAME='UnseenHand_F61_Bench_X1C_PETG_v02.3mf'
PT=TMP/'witness'
PD=D5/'bench'
CAD=Path('04_cad/bench')
GD=Path('03_analysis/grip/sharing')
ARM=60.
def roundrect(x0,x1,y0,y1,z0,z1,r):
 s=box(x0,x1,y0,y1,z0,z1)
 return s.fillet(r,[e for e in s.Edges() if abs(e.Length()-(z1-z0))<.001 and abs((e.startPoint()-e.endPoint()).z)>1.e-6])
@lru_cache(None)
def base():
 # Flat tabletop. The clamp body lies at the rear left. Its fixed jaw sits UNDER the lower saddle.
 # Integrated catch limits fall if the witness loses engagement.
 b=go(roundrect(-20.,103.,-36,24.,31.5,33.7,4.),R('x',90))
 b=b.fuse(box(-18.,18.,-31.67,-14.5,-32.,-26.0),box(-18.,18.,-31.67,-14.5,-4.55,1.))
 b=b.fuse(box(-15.5,15.5,-31.9,-11.75,-34.8,-31.9),box(-15.5,15.5,-31.7,-12.40,.9,2.65))
 # Registration only at the ends of the saddle. Relieve the 0.36 mm printing clearance.
 b=b.cut(box(-16,16,-14.5,-11.,-32.34,-31.6),box(-16,16,-14.5,-11.,.8,1.34))
 for z0,z1 in [(-31.6,-26.5),(-4.35,.5)]:
  b=b.fuse(box(17.9,20.4,-31.8,-11.6,z0,z1)).cut(box(17.6,18.36,-14.5,-11.,z0-.1,z1+.1))
 b=b.fuse(box(25.,98.,-31.9,-26.7,-12.5,22.5))
 # Recesses remove material, leaving a closed bearing strip under each side of the lever frame.
 b=b.cut(box(37.,86.,-30.8,-26.,-7.8,17.5))
 return solid(b.clean())
@lru_cache(None)
def seat():
 # Upper half. Print the same shape twice, flip about Z to make the lower saddle.
 # Open split permits nominal 1.30 mm total flex. Rear land gives a reaction behind the clamp pad.
 b=box(-18,18,.65,14.5,-32.,1.0)
 b=b.fuse(box(-18,18,0.,1.,-32.,-27.))
 b=b.cut(cz(16.2,0.,0.,-32.2,-2.50),cz(20.,0.,0.,-2.50,.20),cz(18.8,0.,0.,.20,1.4))
 return solid(b.clean())
def socket():
 # Clearance around the 18 involute teeth. Symmetric polygon, positive angular gap at both flanks.
 points=[]
 pitch=2*np.pi/18
 for i in range(18):
  for r,theta in [(6.65,-.118),(6.92,-.111),(7.35,-.092),(7.79,-.064),(8.20,-.050),(8.20,.050),
                  (7.79,.064),(7.35,.092),(6.92,.111),(6.65,.118)]:
   points.append((r*np.cos(i*pitch+theta),r*np.sin(i*pitch+theta)))
 return prism(points,'z',3.10,8.46)
@lru_cache(None)
def lever(radius=ARM):
 # The flat front face z=22.4 is the build plate. Insert a weighed block from the rear.
 # The centre pin only limits translation, it must turn freely before loading.
 s=cz(25.40,0,0,3.50,22.40)
 r=radius
 collar=roundrect(r-35.3,r+35.3,-20.20,20.20,-10.0,22.4,2.1)
 collar=collar.cut(box(r-32.4,r+32.4,-17.40,17.40,-10.5,23.0))
 for j in (-1.,1.):
  collar=collar.fuse(box(r-31.,r+31.,j*15.60-2.10,j*15.60+2.10,20.40,22.4))
 s=s.fuse(collar,box(8.,r-33.5,-5.2,5.2,3.70,22.4))
 s=s.cut(socket())
 s=s.fuse(cz(6.06,0,0,1.75,9.),cz(2.78,0,0,-1.93,1.93),cone(2.3,2.78,0,0,-2.19,-1.92))
 return solid(s.clean())
def set_pos(radius=ARM):
 # Block lies with its engraved side uppermost. R-L dimension 64, up 34, front-back 40.
 w=np.eye(4)
 w[:3,:3]=np.array([[0,1,0],[0,0,1],[1,0,0]])
 w[:3,3]=[radius,-17.40,.40]
 return w
def fixture(radius=ARM,code='B2'):
 return {'T90':base(),'T91A':seat(),'T91B':go(seat(),R('z',180)),'T92':lever(radius),
         'S90':pinion(),'disc':horn(True,True),'load':go(block(code),set_pos(radius))}
def check(radius=ARM):
 d=fixture(radius)
 for k,v in d.items():
  m=mesh(v)
  print(k,'valid',v.isValid(),m.is_volume,'bbox',bounds(v).round(3),'g if solid',round(v.Volume()*.00127,2),flush=True)
  assert v.isValid() and m.is_volume
 for n,(k,v) in enumerate(d.items()):
  for other,q in list(d.items())[:n]:
   x=v.distance(q);a=0.
   if x<.0001:a=sum(p.Volume() for p in v.intersect(q).Solids())
   print(k,other,'gap',round(x,4),'IV',round(a,6),flush=True)
   assert a<1e-6
def make(radius=ARM):
 for d in (PT,PD,CAD):d.mkdir(exist_ok=True,parents=True)
 d=fixture(radius)
 plates=[('T90   Unpowered witness fixture',[]),('S90   F61 witness only',[])]
 for k,n,axis,xy,group in [('T90','Stand with catch','y',(93.,173.),'fixed'),
              ('T91A','Top saddle','-y',(193.,171.),'load'),
              ('T91B','Lower saddle','y',(193.,110.),'load'),
              ('T92','Gravity arm','-z',(93.,94.),'bearing'),
              ('S90','Witness only','-z',(128.,128.),'drive')]:
  g=d[k];u=DIRS[axis] if k!='S90' else R('z',10.)@DIRS[axis]
  m=mesh(g).apply_transform(u);assert m.is_volume
  obj=m.copy().apply_translation(-np.r_[m.bounds.mean(0)[:2],m.bounds[0,2]])
  obj.export(str(CAD/(k+'.stl')));g.exportStep(str(CAD/(k+'.step')))
  plates[1 if k=='S90' else 0][1].append(dict(name=k+' - '+n,mesh=m,settings=profile(group,False),xy=xy,source=u))
 asm=cq.Assembly(name='UH02_Witness_Reference')
 for k,v in d.items():asm.add(v,name=k)
 asm.export(str(CAD/'Reference.step'))
 plate_check(plates)
 save_json(PT/'centers.json',pack(PT/'input.3mf',plates,title='Unseen Hand | optional bench fixture | PETG | v02'))
 save_json(PT/'titles.json',[q[0] for q in plates])
 studio(PT,'input.3mf',NAME,prefix='save')
 studio(PT,NAME,'sliced.3mf',0)
 audit(PT,'sliced.3mf',save_paths=True)
def review():
 titles=text_json(PT/'titles.json')
 check_arch(PT,NAME,True,titles,(5,0),PD)
 slice_report(PT,True,NAME,PD,[2],categories=[('fixture',[1]),('witness',[2])])
 islands.D5=PD;islands.review(PT)
 shutil.copyfile(PT/NAME,PD/NAME)
 project_settings.extract(PD)
 assert digest(PT/NAME)==digest(PD/NAME)
if __name__=='__main__':
 if 'check' in sys.argv:check()
 if len(sys.argv)==1 or 'make' in sys.argv:make()
 if len(sys.argv)==1 or 'review' in sys.argv:review()
