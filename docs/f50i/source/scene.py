"""Visual display geometry — symbols on the 38 mm PCB and example harness are illustrative.
Meshes of the mount, F50, motor and fingers are the actual parts.
"""
from motion import *
from fittings import fitting_set,mesh as render_mesh
import shapely.geometry as sh
from collections import defaultdict
from scipy.spatial.transform import Rotation
def tube(v,r=2.,s=20):
 v=A(v);ds=np.gradient(v,axis=0);ds/=np.linalg.norm(ds,axis=1)[:,None]
 t=np.arange(s)*np.pi*2/s
 a=unit(np.cross(ds[0],np.eye(3)[np.argmin(abs(ds[0]))]))
 rings=[]
 for p,d in zip(v,ds):
  a=unit(a-(a@d)*d);b=np.cross(d,a)
  rings.append(p+r*(np.cos(t[:,None])*a+np.sin(t[:,None])*b))
 ns=s*len(v);face=[]
 for i in range(0,ns-s,s):
  for j in range(s):
   x=i+j;y=i+(j+1)%s
   face.extend([(x,y,y+s),(y+s,x+s,x)])
 for j in range(s):
  face.extend([(ns,(j+1)%s,j),(ns+1,ns-s+j,ns-s+(j+1)%s)])
 return tm.Trimesh(np.vstack(rings+[v[0],v[-1]]),A(face),process=False)
def profile(poly,h,z):
 return tm.creation.extrude_polygon(poly,h,engine='manifold').apply_translation([0,0,z])
def square(w,h,r,c=(0,0)):
 x,y=c
 return sh.box(x-w/2+r,y-h/2+r,x+w/2-r,y+h/2-r).buffer(r,quad_segs=6)
def pcbmock():
 g=defaultdict(list)
 def box(m,x,y,z,dx,dy,dz,rad=0):
  g[m].append(profile(square(dx,dy,rad,(x,y)),dz,z) if rad else tm.creation.box([dx,dy,dz],T(x,y,z+dz/2)))
 def lathe(m,r,z1,z2,x=0,y=0,inner=0,seg=80):
  mat=T(x,y,(z1+z2)*.5)
  if inner>0:q=tm.creation.annulus(r_min=inner,r_max=r,height=z2-z1,sections=seg,transform=mat)
  else:q=tm.creation.cylinder(radius=r,height=z2-z1,transform=mat,sections=seg)
  g[m].append(q)
 side=square(38.,38.,.32)
 for i in (-1,1):
  for j in (-1,1):
   x,y=PITCH*.5*i,PITCH*.5*j
   side=side-sh.Point(x,y).buffer(1.35,quad_segs=20)-sh.Point(i*17.,j*17.).buffer(1.03,quad_segs=15)
   for z in [-.784,.748]:lathe('gold',1.93,z,z+.036,x,y,inner=1.36,seg=48)
   lathe('gold',1.36,-.75,.75,x,y,inner=1.34,seg=48)
   for a,b in [(8.15*i,16.49*j),(16.49*i,8.15*j)]:
    side=side-square(*( (12.20,.64)if abs(b)>15 else(.64,12.20)),.31,c=(a,b))
  for a,b in [(0.,16.49*i),(16.49*i,0.)]:
   side=side-sh.Point(a,b).buffer(.3,quad_segs=12)
   lathe('gold',.52,.75,.785,a,b,inner=.305,seg=24)
 g['pcb'].append(profile(side,1.5,-.75))
 for sign in (-1,1):
  for i in range(-6,7):
   a=12.05*sign;b=i*1.73+(.33 if sign>0 else 0)
   box('chip',a,b,.745,1.04,1.06,.66,.09)
   for t in [-1,1]:box('tin',a,b+.46*t,.735,1.08,.24,.71,.04)
   box('gold',14.24*sign,b,.753,.59,.47,.024,.04)
  for k in range(5):
   a=sign*(9.96+k*.42)
   box('trace',a,2.4,.75,.11,8.4,.028,.015)
   box('trace',sign*9.,6.6+.35*k,.75,2+abs(a)-9.65,.09,.029,.022)
  for k in range(-4,5):
   a=k*2.15
   if sign>0 or abs(k)>2:
    box('graphite',a,12.54*sign,.75,1.26,.88,.60,.12)
    for t in [-1,1]:box('tin',a+t*.58,12.54*sign,.739,.25,.91,.64,.045)
   lathe('gold',.275,.75,.795,a,14.3*sign,seg=18)
   lathe('pcb',.153,.786,.806,a,14.3*sign,seg=18)
 # Small status block and front contacts. Mounting pitch in this display is an assumed example.
 box('chip',-.8,-12.78,.748,6.6,2.9,1.4,.34)
 box('led',-.8,-12.78,2.08,3.2,1.4,.285,.19)
 # Rear components and a substitute envelope for the connector
 end=pts(inv(BOARD_TO_G),rear_route()[0][-1])
 box('graphite',0,6,-2.12,18.,12.,1.42,.6)
 box('chip',4.3,5.4,-3.10,10.3,10.3,1.1,.76)
 for k in range(8):box('tin',-9.85,k*1.43+1.1,-1.93,1.35,.73,1.22)
 box('chip',end[0]+5.75,end[1],end[2]-2.25,11.5,8.4,-.75-end[2]+2.25,.76)
 for i in range(3):box('graphite',end[0]+.75+i*.82,end[1],end[2]-2.55,.35,6.35,.55,.10)
 # Approximate M12-style lens module for scale. Dark thin rings indicate the focus collar.
 box('chip',0.,0.,.73,17.8,17.8,4.82,1.45)
 for sg in (-1,1):
  lathe('graphite',1.90,.79,6.95,0.,sg*9.14,seg=48)
  lathe('steelDark',.95,6.95,7.01,0.,sg*9.14,inner=.42,seg=32)
 first_ring={k:len(ls)for k,ls in g.items()}
 lathe('graphite',8.35,4.45,9.1,seg=100)
 lathe('black',8.05,9.,9.95)
 lathe('graphite',7.59,9.65,11.30)
 lathe('black',6.10,10.84,17.75)
 for i in range(13):lathe('graphite',6.27,11.05+.46*i,11.27+.46*i,seg=96)
 lathe('black',8.35,10.65,12.8)
 for i in range(50):
  g['graphite'].append(tm.creation.box([.35,.73,1.94],R('z',360*i/50)@T(8.31,0.,11.72)))
 lathe('graphite',8.68,16.96,17.55)
 lathe('black',8.94,17.54,25.59,inner=6.85,seg=112)
 lathe('graphite',8.78,25.55,25.94,inner=6.91,seg=112)
 for r in (7.24,7.55,8.16):
  lathe('black',r,25.90,26.,inner=r-.13,seg=120)
 lathe('black',7.28,20.,25.45,inner=6.05,seg=112)
 lathe('iris',6.45,20.,24.12,seg=112)
 glass=tm.creation.icosphere(subdivisions=4,radius=1.).apply_scale([6.18,6.18,1.28]).apply_translation([0.,0.,24.02])
 g['glass'].append(glass)
 # Use the user's measured maximum diameter and protrusion; the focus-ring details are illustrative.
 z0=4.45;zscale=(TIP_N-z0)/(26.-z0)
 for k,ls in g.items():
  for seg in ls[first_ring.get(k,0):]:
   seg.apply_translation([0.,0.,-z0])
   seg.apply_scale([LENS_OD/17.88,LENS_OD/17.88,zscale])
   seg.apply_translation([0.,0.,z0])
 return {k:combined(v).apply_transform(BOARD_TO_G)for k,v in g.items()}
def pieces(use_wrist=True):
 obj={}
 def add(n,m,mat,component,kind='',idx=0):
  obj[n]=dict(mesh=m,mat=mat,group=component,move=kind,idx=idx)
 trans={'FO':'orange','FR':'red','housing':'servo','bus':'wire','power':'aluminium','metal':'steel','screw':'steelDark','idler':'steelDark'}
 for k,m in bodies(40).items():
  if k=='F50':continue
  mat=trans[tool[k]['tone'] if k in tool else k]
  move='jaw'+k[-1] if k[:3] in ('F62','F63','F64') else 'pinion' if k in ['F61','F6horn','F6screw'] else ''
  add(k,m,mat,'tool',move)
 add('F50I',tri(TMP/'combined.stl'),'orange','carrier','fixed')
 for k,m in pcbmock().items():add('B201_'+k,m,k,'camera','board')
 seg,plug=rear_route();add('USB',tube(seg),'wire','cable')
 for key,(s,metal,group) in fitting_set().items():
  add(key,render_mesh(s,.009,.11),metal,group,group)
 if use_wrist:
  load_fk();import frames
  pose=inv(frames.J[5]@R('z',2.789)@G)
  for name,entry in mp['meshes'].items():
   if entry['link']=='wrist_link':
    mat=trans[name.split('_')[-1]];add(name,imesh(name).copy().apply_transform(pose),mat,'wrist')
  for key,r in [('C56',2.),('56b',1.6)]:
   a0,p0=bank(key)
   q=pts(pose,p0[np.argmin(abs(a0-2.789))])
   if key=='56b':q=np.vstack([q,[4.95,14.,-45.]])
   add('route_'+key,tube(q,r),'wire' if key=='C56' else 'graphite','wrist')
 return obj
def prepare():
 lib=pieces()
 d=TMP/'display';d.mkdir(exist_ok=True,parents=True)
 meta={}
 for key,item in lib.items():
  m=item.pop('mesh')
  meta[key]=dict(**item,bounds=m.bounds,faces=len(m.faces))
  np.savez(d/(key+'.npz'),v=m.vertices.astype('f4'),f=m.faces.astype('i4'))
 save(d/'geometry.json',dict(camera=CAM,parts=meta))
 print(len(meta),'items',sum(v['faces']for v in meta.values()),flush=True)
if __name__=='__main__':prepare()
