"""Optional camera clearance only. No camera/mount on the released hardware list.
One potential lens origin, a removable plug gauge and a straight sight-line survey.
Does not infer actual optics, viewing angle, cable type, focal length or board fit."""
from rangecheck import *
from loftwire import cables,read_bank
from tones import SHOW
from numba import njit
dest=Path('02_mechanism')
BOX=np.array([30.,32.,25.])
ORIGIN=np.array([0.,54.,-24.])
LENS=ORIGIN+[0.,0.,12.5]
DIREC=np.array([0.,0.,65.])-LENS
DIREC/=np.linalg.norm(DIREC)
U=np.array([1.,0.,0.]);V=np.cross(DIREC,U)
def camera():
 return tm.creation.box(BOX,T(ORIGIN))
def endblock(last,ext=0.):
 return tm.creation.box([8.,16.,12.],T(last+[-ext,8.,0.]))
def check(unit,others):
 a=Item(unit)
 g=sorted((float(a.distance(m)),k) for k,m in others.items() if a.lower(m)<16.)
 return g[:3] if g else [[16.,'upper cap']]
@njit(cache=True)
def rays(origin,points,tri):
 count=len(points)
 hit=np.full(count,1.001)
 for j in range(len(tri)):
  t=tri[j];p=t[0];a=t[1]-p;b=t[2]-p;s=origin-p
  q=np.array([s[1]*a[2]-s[2]*a[1],s[2]*a[0]-s[0]*a[2],s[0]*a[1]-s[1]*a[0]])
  dist=b[0]*q[0]+b[1]*q[1]+b[2]*q[2]
  for i in range(count):
   x=points[i,0]-origin[0];y=points[i,1]-origin[1];z=points[i,2]-origin[2]
   mx=y*b[2]-z*b[1];my=z*b[0]-x*b[2];mz=x*b[1]-y*b[0]
   d=mx*a[0]+my*a[1]+mz*a[2]
   if abs(d)<1.e-8:continue
   r=dist/d
   if r<=.000001 or r>=min(1.-1.e-6,hit[i]):continue
   u=(s[0]*mx+s[1]*my+s[2]*mz)/d
   if u<0 or u>1:continue
   v=(x*q[0]+y*q[1]+z*q[2])/d
   if v>=0 and v+u<=1:hit[i]=r
 return hit
def evaluate():
 d=installed('F')
 R0=inv(fk(SHOW)[5]@GR0)
 tip=pts(R0,cables('F',SHOW,read_bank('F','d5'))['CAM'][-1])
 base={k:p['mesh'].copy().apply_transform(inv(GR0)@p['tr']) for k,p in d.items() if p['node']==5}
 box=camera();gauge=endblock(tip);parts={k:Item(m) for k,m in base.items()}
 check0=check(box,parts)
 parts['camera']=Item(box)
 check1=[check(endblock(tip,h),parts)[0] for h in np.arange(0.,20.01,.25)]
 ring={};allviews=[];samples=[]
 for w in [2.,10.,20.,40.,60.,75.,82.,84.]:
  pieces={k:m.copy().apply_transform(inv(GR0)@change_width(k,w)@GR0) for k,m in base.items() if m.bounds[1,2]>=LENS[2]}
  obj=compound(pieces.values())
  x=np.linspace(-w/2.+min(1.,w/6),w/2.-min(1.,w/6),19)
  z=np.arange(50.,79.,2.)
  # Probe a notional face towards the camera (+Y) as well as the centre plane.
  row={}
  for y in [0.,15.]:
   xyz=np.array([[i,y,k] for k in z for i in x])
   dist=rays(LENS,xyz,np.ascontiguousarray(obj.triangles))
   ok=dist>1.
   rel=xyz-LENS
   hd,vd=[np.rad2deg(np.arctan2(rel@u,rel@DIREC)) for u in [U,V]]
   row[str(y)]=dict(visible=ok.sum(),samples=len(xyz),hFOV_deg_min=2.*abs(hd).max(),vFOV_deg_min=2.*abs(vd).max(),centre_visibility=ok.reshape(len(z),len(x))[:,len(x)//2].sum())
   samples.extend([w,*p,h,v,f,bool(b)] for p,h,v,f,b in zip(xyz,hd,vd,dist,ok))
  ring[str(w)]=row
  print(w,row['0.0']['visible'],row['15.0']['visible'],round(row['15.0']['hFOV_deg_min'],1),round(row['15.0']['vFOV_deg_min'],1),flush=True)
 print('Hood outlet',tip,'camera gap',check0,'endblock',min(check1))
 # Transform a potential box/connector through rotations about J5 against the adjacent wrist.
 body=Item(compound([box,gauge]))
 near=Item(compound(p['mesh'].copy().apply_transform(p['tr']) for p in d.values() if p['node']==4))
 for a in np.arange(-80.,85.05,.25):
  body.update(J[5]@R('z',a)@GR0)
  allviews.append([body.distance(near),a])
 print('roll gap',min(allviews))
 info=dict(ref='G; hypothetical 30 g camera, no camera hardware in kit BOM, no fixture included',camera_box=BOX,center=ORIGIN,lens=LENS,aim=DIREC,
    outlet=tip,plug_bounds=gauge.bounds,hood_camera_distances=check0,minimum_side_entry=min(check1),
    minimum_to_J4_at_0p25=min(allviews),field=ring,
    assumptions='Probe an empty gap, X from within 1 mm of each finger, G.Z 50:2:78. Point optics aimed at G (0,0,65); visibility only against the rigid gripper assembly, no scene, plugged housing or image quality model. Plug gauge slides through 20 mm in -X in free space beyond outlet, never through a closed hood.')
 save_json(dest/'camera_space.json',info)
 with (dest/'camera_rays.csv').open('w',encoding='utf-8-sig',newline='') as f:
  t=csv.writer(f);t.writerow(['gap_mm','G_X','G_Y','G_Z','u_deg','v_deg','first_intersection_depth_1p001_if_clear','clear']);t.writerows(samples)
if __name__=='__main__':evaluate()
