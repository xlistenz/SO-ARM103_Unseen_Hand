"""Grasp screening on the actual opposed F62 faces. Items are feasibility gauges, not kit parts.
The pressure model provides a sufficient uniform-normal trial field and a separate aggregate
lower bound on friction. No friction, pad flatness, compliance or force controller is calibrated.
100 Hz illustrative test motions. Units N, mm, s, kg unless indicated.
"""
from order import staged,Item,matrix,actuator
from trial import *
from shapely import Polygon,union_all,box as rect,Point,LineString,contains_xy
from scipy.spatial import ConvexHull
from itertools import product
from functools import lru_cache
import trimesh as tm
WG=D3/'grip'
R=18.*2.512/(2.*np.pi)
SF=1.5
EFF=.82
@lru_cache(1)
def pads():
 s=staged(40.)
 faces=[]
 for key,side in [('F62R',1),('F62L',-1)]:
  t=np.array(s[key].m.triangles)
  mask=np.max(abs(t[:,:,0]-20*side),axis=1)<1.e-4
  face=union_all([Polygon(v[:,1:]) for v in t[mask]]).intersection(rect(-31.,30.,31.,81.))
  faces.append(face)
 assert faces[0].symmetric_difference(faces[1]).area<1.e-7
 return faces[0]
def objects():
 p=pads();entry=staged(40.)
 result=[]
 for form,width,sz,ct in [
    ('straight',40.,[40,30,34],70.5),('side',40.,[40,44,26],64.5),('cube',75.,[75]*3,64.5),
    ('cylinder_y',70.,[70,76,70],64.5),('sphere',60.,[60]*3,64.5),('pen_y',10.,[10,120,10],66.0)]:
  if form=='sphere':m=tm.creation.icosphere(subdivisions=4,radius=width*.5)
  elif form in ['cylinder_y','pen_y']:m=tm.creation.cylinder(radius=width*.5,height=sz[1],sections=192,transform=Rot_y())
  else:m=tm.creation.box(extents=sz)
  m.apply_translation([0.,0.,ct]);ob=Item(m)
  other=1000.;near='';seat=None;free=None
  sample=np.linspace(width,82.,45)
  for w in sample:
   g={k:matrix(k,w) for k in 'PLRS'}
   for k,a in entry.items():
    a.update(g[actuator(k)])
    if k in ('F62R','F62L'):
     gap=a.distance(ob)
     if w==width:
      assert abs(gap)<.005,(form,k,gap)
      seat=gap
     else:assert gap>(w-width)*.5-.005
     if w==82.:free=gap
     continue
    if a.lower(ob)>other:continue
    d=a.distance(ob)
    if d<other:other=d;near=k
    assert d>0.,(form,k,w,d)
  if form in ['cube','side','straight']:
   shape=p.intersection(rect(-sz[1]*.5,ct-sz[2]*.5,sz[1]*.5,ct+sz[2]*.5))
   area=shape.area;line=0.;kind='area'
  else:
   area=0.
   if form=='sphere':
    assert p.contains(Point(0.,ct));line=0.;kind='point'
   else:line=p.intersection(LineString([(-sz[1]*.5,ct),(sz[1]*.5,ct)])).length;kind='line'
  result.append(dict(gauge=form,box_in_G_mm=sz,center_Z=ct,min_to_non_jaw=other,nearest=near,
      min_gap_at_size=seat,clear_each_at_82=free,ideal_support=kind,ideal_face_overlap_mm2=area,ideal_line_mm=line,
      positions=len(sample)))
  print(form,'nearest',near,round(other,3),'area or length',round(max(area,line),2),flush=True)
 save_json(WG/'samples.json',dict(x_axis='closing',inner_planar_patch_yz_bounds=p.bounds,patch_mm2=p.area,
                                samples=result,note='Nominal G frame only. No bars beyond the local mounted gripper, camera, table, second arm or cables in this gauge check. Rounded items have no area grip in ideal rigid contact.'))
def Rot_y():
 return rr((1.,0.,0.),(0.,0.,-1.))
def angles(h):
 s=h['box'][:,:3,:3];dt=1./h['Hz']
 # column vectors. Relative angular rates and derivatives in item coordinates.
 W=s.transpose(0,2,1)@np.gradient(s,dt,axis=0)
 w=np.array([W[:,2,1]-W[:,1,2],W[:,0,2]-W[:,2,0],W[:,1,0]-W[:,0,1]]).T*.5
 return w,np.gradient(w,dt,axis=0)
def times(a,b):return np.einsum('nij,nj->ni',a,b)
def required(h,tr,cg=np.zeros(3),mass=.100,inertia_kgmm2=None):
 a=h['box'][:,:3,:3];rt=a.transpose(0,2,1)
 dt=1./h['Hz'];w,dw=angles(h)
 rot=tr.item[:3,:3]
 com=h['center']+a@(rot.T@cg)
 ag=np.gradient(np.gradient(com,dt,axis=0),dt,axis=0)*.001
 f=mass*times(rt,ag+np.r_[0,0,G])
 # illustrative solid box about its displaced centre (same centroidal inertia as the nominal box).
 diag=(np.sum(tr.object**2)-tr.object**2)*mass/12.
 if inertia_kgmm2 is None:
  torque=(dw*diag+np.cross(w,w*diag))*.001+np.cross(rot.T@cg,f)
 else:
  I=A(inertia_kgmm2)
  torque=(dw@I.T+np.cross(w,w@I.T))*.001+np.cross(rot.T@cg,f)
 return f[h['on']]@rot.T*SF,torque[h['on']]@rot.T*SF
def cop(tr,pitch=.2):
 y,z=tr.object[1:];z0=tr.center[2]
 corners=pts(tr.item,[[0.,j*y*.5,k*z*.5] for j,k in [(-1,-1),(1,-1),(1,1),(-1,1)]])
 shape=pads().intersection(Polygon(corners[:,1:]))
 lo,bot,hi,top=shape.bounds
 # grid approximates the area integrals. Hull vertices of the true patch test the shear peak.
 uy=np.arange(np.floor(lo/pitch)+.5,np.ceil(hi/pitch)+.1)*pitch
 uz=bot+np.arange(pitch*.5,top-bot,pitch)
 a,b=np.meshgrid(uy,uz);inside=contains_xy(shape,a,b)
 coords=np.column_stack([a[inside],b[inside]])
 mean=np.array(shape.centroid.coords)[0];J=((coords-mean)**2).sum(1).mean()
 bound=np.asarray(shape.convex_hull.exterior.coords)[:-1]
 return shape.area,mean,J,bound
def traction(tr,h,cg,mass=.100,inertia_kgmm2=None):
 f,torque=required(h,tr,cg,mass,inertia_kgmm2)
 a,c,J,bound=cop(tr)
 # Express moment requirement about average contact centre, still at x=0.
 moment=torque-np.cross(np.r_[0.,c-tr.center[1:]],f)
 # Equal sharing of the residual twisting moment between the two pads.
 intercept=f[:,1:3]*.5;diff=np.column_stack([moment[:,2],-moment[:,1]])/tr.width
 T=[];low=[]
 react=np.zeros_like(f);support=react.copy()
 for sign in [1.,-1.]:
  t=intercept+sign*diff
  peaks=np.zeros(len(f))
  # A * shear(y,z) = F_t + (Mx/2) * [ -dz, dy ] / J
  for dy,dz in bound-c:
   mag=np.linalg.norm(t+moment[:,0:1]*[[-dz,dy]]/(2.*J),axis=1)
   peaks=np.maximum(peaks,mag)
  T.append(peaks);low.append(np.linalg.norm(t,axis=1))
  sample=np.column_stack([f[:,0]*.5,t]);react+=sample
  support+=np.cross(np.r_[tr.width*.5*sign,0.,0.],sample)
  support[:,0]+=moment[:,0]*.5
 assert np.max(abs(react-f))<.000001 and np.max(abs(support-moment))<.000001
 return np.stack(T,1),np.stack(low,1),f,torque,c
def normal(peak,f,mu):
 # x=+w/2 pad pushes in -x; x=-w/2 in +x. Total L-R = Fx.
 R0=peak[:,0]/mu;L0=peak[:,1]/mu
 base=np.maximum(R0+f[:,0]*.5,L0-f[:,0]*.5)
 return base+np.abs(f[:,0])*.5
def rack(N,z,rail,load):
 c=2.*9.7/14.+.5*np.tan(np.deg2rad(20))
 force=(N*(1.+2.*rail*(z-11.)/14.)+rail*(load*.5+.18)+.13)/(1.-rail*c)
 return force,2.*R*force*.001/EFF
def scenarios():
 curves=text_json(WG/'pinion.json')
 limits={j:next(x for x in reversed(curves) if x['pins']==j) for j in [1,2,4]}
 rows=[];meta={};wrench=[]
 for tr in testset():
  h=history(tr,100);t=h['t'][h['on']]
  area,ctr,J,ex=cop(tr)
  meta[tr.name]=dict(geometric_area_per_face_mm2=area,centre_G_yz=ctr,polar_radius=np.sqrt(J),
    pitch_sensitivity_pct=100.*(cop(tr,.10)[2]/J-1.))
  for cg in [(0.,0.,0.),(5.,0.,0.),(0.,3.,0.),(0.,0.,3.),(5.,3.,3.)]:
   peak,lo,f,tq,c=traction(tr,h,cg)
   if not any(cg):
    rows_here=np.column_stack([t,f,tq,peak,lo])
    table(WG/(tr.name+'_contact.csv'),['time','Fx_N','Fy_N','Fz_N','Mx_Nmm','My_Nmm','Mz_Nmm','shear_R_N','shear_L_N','lower_R_N','lower_L_N'],rows_here)
   for mu,rail in product([.20,.30,.40,.45,.50,.6],[.08,.12,.18,.25]):
    N=normal(peak,f,mu);N0=normal(lo,f,mu)
    load,torque=rack(N,c[1],rail,np.linalg.norm(f,axis=1))
    j=np.argmax(load)
    factor=load[j]/EFF
    record=[tr.name,*cg,mu,rail,t[j],N0.max(),N.max(),load[j],torque[j]]
    for count in [4,2,1]:
     record.extend([1./(limits[count]['lugs'][k]*factor) for k in ['raw_ratio','patch_ratio']])
    record.extend([1./(limits[4]['teeth'][k]*factor) for k in ['raw_ratio','patch_ratio']])
    rows.append(record)
    if not any(cg) and mu==.45 and rail==.12:
     print(tr.name,'N',round(N.max(),2),'torque',round(torque[j],4),'raw root 4/2',np.round(record[11:15:2],2),flush=True)
     meta[tr.name].update(central=dict(face_normal_N=N.max(),rack_N=load[j],shaft_Nm=torque[j],lug_factor4=record[11],lug_factor2=record[13],tooth_factor=record[-2],t=t[j]))
 with open(WG/'contact_sensitivity.csv','w',newline='',encoding='utf-8-sig') as f:
  wr=csv.writer(f);wr.writerow('case,cg_x,cg_y,cg_z,mu_face,mu_rail,peak_t_s,translational_lower_N,trial_field_N_per_jaw,force_each_rack_N,tau_Nm,lug4_raw,lug4_patch,lug2_raw,lug2_patch,lug1_raw,lug1_patch,tooth4_raw,tooth4_patch'.split(','))
  for r in rows:wr.writerow([r[0],*np.round(r[1:],7)])
 save_json(WG/'contact_model.json',dict(model='100 g solid box. 100 Hz carried windows. g and inertia multiplied by 1.5. Equal and uniform pressure patches, separate net normal balance, linear torsional shear. Lower bound is for the assumed uniform-normal wrench allocation. Trial field includes the maximum corner. Guide and PETG friction unmeasured. Pinion FEA factors use the 0.27 mm mesh. Central values assume mu_face 0.45 and mu_rail 0.12. At least two faces must maintain contact. Overshoot, creep, moisture, print anisotropy, clearance and servo force control still require tests.',assumptions=dict(SF=SF,efficiency=EFF),cases=meta))
if __name__=='__main__':objects();scenarios()
