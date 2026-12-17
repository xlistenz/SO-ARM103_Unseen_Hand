"""Fuse the bicubic spatial lattice into STEP motor ends and a continuous channel seat."""
from links import *
from sapwood import Branch,arm_part
from grove import brep
from intersect3 import colliding
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
import time
XFRONT=-21.64
XREAR=44.82
def precise(s):
 g=GProp_GProps();BRepGProp.VolumePropertiesGK_s(s.wrapped,g,1.e-6,True,True,False,False,False)
 return g.Mass()
def lip():
 # Support ribs and opposing snap-catches retain the exact cover interface.
 # Shallow radiused return along the inside limits the obstruction of the open frame.
 poly=[(-3.2,-5.68),(3.2,-5.68),(5.66,-3.46),(4.91,0.),(4.91,1.71),(4.47,2.15),(3.4,2.15),(3.4,0.),(-3.4,0.),(-3.4,2.15),(-4.47,2.15),(-4.91,1.71),(-4.91,0.),(-5.66,-3.46)]
 s=prism(poly,'x',-19.,45.44)
 ed=[e for e in s.Edges() if e.Length()>63 and e.Center().z<-2.9]
 s=s.fillet(1.60,ed)
 return solid(s.cut(*sockets()))
def skelemat(p):
 # local control coordinates x,z,h are left-handed. Pre-swap when fitting surfaces.
 return norm(p)
def railmats(p,arm):return [cmatrix(p,j) for j in ([-1] if arm=='L' else [-1,1])]
def cage(p,pf,depth=2):
 v=np.load(pf)
 P=v['P'][:,[0,2,1]]
 return go(brep(P,v['F'],depth),norm(p))
def shoulder_web(p,sign,revised=False):
 w=31.7 if p=='upper' else 30.2
 z=np.sort(np.array([18.62,w-1.45])*sign)
 poly=[(44.82,21.62),(44.82,27.78),(51.,29.35),(55.3,29.05),(65.60,23.26),(65.60,21.62)]
 if revised:
  drive=sign==(1 if p=='upper' else -1)
  z=np.sort(np.array([18.92 if drive else 20.68,w-(.91 if drive else 1.78)])*sign)
  if p=='fore' and not drive:z=np.array([20.79,27.43])
  poly=[(44.82,21.62),(44.82,28.55),(50.2,30.47),(55.25,29.82),(65.6,23.20),(65.6,21.62)] if drive else [
    (44.82,21.62),(44.82,26.81),(50.2,27.55),(53.5,27.22),(62.4,23.01),(62.4,21.62)]
  if p=='fore' and not drive:poly=[(44.82,21.62),(44.82,26.81),(49.8,27.41),(53.08,26.98),(59.67,22.77),(59.67,21.62)]
 r=prism(poly,'z',*z)
 ed=[e for e in r.Edges() if e.Center().y>(26.9 if revised else 28.5) and abs(e.Center().x-44.82)>.05 and np.ptp(bounds(e)[:,2])>6.]
 if ed:r=r.fillet(4.38,ed)
 ed=[e for e in r.Edges() if e.Center().y>24. and abs(e.Center().x-44.82)>.05 and abs(e.Center().z-np.mean(z))>3.]
 if ed:r=r.fillet(1.33,ed)
 return go(r,norm(p))
def split(p,arm,sub='T',rib=True,tall=False,revised=False):
 # Read the already drilled solid. The fresh core and the new rail ledges meet
 # the original end interfaces at the specified transverse sections.
 s=getlink(p,arm,sub).copy()
 outer=s.cut(go(box(XFRONT,XREAR,-7,42,-48,48),norm(p)))
 assert 2<=len(outer.Solids())<=4,len(outer.Solids())
 if revised:
  # Allow additional shaft-end clearance at the centre, leaving the M3
  # pattern, contact planes and sliding entrance unchanged.
  x,y=(65.085,12.) if p=='upper' else (64.8499,-32.)
  outer=outer.cut(cz(7.04,x,y,-19.48,-17.94))
  # Round the free ends of the cheek lands before adding the freeform roots.
  ends=[]
  for obj in outer.Solids():
   ed=[e for e in obj.Edges() if np.max(abs(bounds(e)[:,0]-XFRONT))<2.e-4]
   if ed:
    obj=solid(obj.fillet(2.26,ed))
   ends.append(obj)
  outer=cq.Compound.makeCompound(ends)
 # brace on the powered cheek reaches up to the original inner shoulder arc
 if tall:outer=outer.fuse(shoulder_web(p,1,revised),shoulder_web(p,-1,revised)).clean()
 elif rib:
  outer=outer.fuse(root_rib(p,27.6,5.35,1))
 return outer
def stats(t,strg,s,multi=True):
 print(round(time.monotonic()-t,2),strg,len(s.Solids()),s.isValid(),round(s.Volume(),1),len(s.Faces()),flush=True)
 if not multi:assert len(s.Solids())==1 and s.isValid()
def merge(name,plain=False,depth=2,flat=True):
 t=time.monotonic()
 part=name[:3];a,p=arm_part(part)
 pf=TMP/'cages'/(name+'.npz')
 print('start',name,flush=True)
 sk=cage(p,pf,depth)
 stats(t,'spline',sk)
 if plain:return sk
 eg=split(p,a,tall=name[3] in 'CD',revised=name[4:] in ('5','7','8','9','X','Y','Z','K'))
 stats(t,'ends',eg)
 ss=sk.fuse(eg)
 stats(t,'ends+core',ss,False)
 sl=lip()
 for m in railmats(p,a):
  ss=ss.fuse(go(sl,m))
  stats(t,'add channel',ss,False)
 if flat:
  ss=ss.cut(go(box(-21.8,45.03,-8.,0.,-40.,40.),norm(p)))
  stats(t,'bed flats',ss,False)
 ss=solid(ss)
 path=TMP/'cages'/(name+'.brep')
 ss.exportBrep(str(path))
 print('actual volume',precise(ss),flush=True)
 m=mesh(ss)
 print('mesh',len(m.faces),m.is_volume,m.volume,m.bounds.round(4),m.body_count,flush=True)
 np.savez(path.with_suffix('.tri.npz'),V=m.vertices,F=m.faces)
 from trimesh.collision import CollisionManager
 cm=CollisionManager();cm.add_object('link',m)
 for mat in railmats(p,a):
  for x in HOOD_CX:
   gap=cm.min_distance_single(mesh(cover(mark='bus')),mat@T(x,0,0))
   print('cover',x,round(gap,4),flush=True)
 print('done',name,round(time.monotonic()-t,2),flush=True)
 return ss
if __name__=='__main__':
 for name in sys.argv[1:]:merge(name)
