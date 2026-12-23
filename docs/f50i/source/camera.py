"""Physical clearance envelopes. No B201 optical prescription is assumed."""
from carrier_specs import *
def camera_temp(pcbShift=0.,height=TIP_N,back=7.5):
 parts={}
 parts['PCB']=cube([-19.,-19.,-.75],[19.,19.,.75])
 # Retain a 1.5 mm edge keepout. Plug is an optional alternative orientation in rear aperture.
 parts['front IC']=cube([-16.5,-16.5,.75],[16.5,16.5,3.1])
 parts['rear IC']=cube([-16.8,-16.8,-back],[16.8,16.8,-.75])
 parts['barrel block']=cube([-10.,-10.,.75],[10.,10.,9.6])
 parts['lens']=tm.creation.cylinder(radius=LENS_OD/2.,height=height-8.,sections=192,transform=T(0,0,(height+8.)/2))
 return {k:m.apply_transform(BOARD_TO_G@T(0,pcbShift,0))for k,m in parts.items()}
def casing():
 return {'added':tri(TMP/'mast.stl')}
def minclear(left,right):
 a=makeFCL(left);b=makeFCL(right)
 return a.min_distance_other(b,return_names=True)
def gaps(p,other):
 scene=makeFCL(other);out={}
 for n,m in p.items():
  dist,key=scene.min_distance_single(m,return_name=True)
  out[n]=[round(float(dist),4),key]
 return out
def fov_test(parts,apertures=(10.,15.,20.,24.,TIP_N),widths=(2,10,20,40,55,70,80,84)):
 from trimesh.ray.ray_pyembree import RayMeshIntersector
 out=[]
 for w in widths:
  geom=bodies(w)
  geom.update(parts)
  ray=RayMeshIntersector(combined(geom.values()))
  for plane in [0.,15.]:
   # Same area and sampling pattern as 02_mechanism/camera_rays.csv
   xx=min(w*.5-1.,w/3.) if w<3. else w*.5-1.
   if w==2:xx=2/3
   targets=A([[x,plane,z] for z in np.arange(50.,79.,2.) for x in np.linspace(-xx,xx,19)])
   for a in apertures:
    lens=O+(a+SHIFT)*N
    d=targets-lens
    axis=d@N
    tx=(d@U)/axis;ty=(d@V)/axis
    hf=float(np.rad2deg(np.arctan(abs(tx).max()))*2)
    vf=float(np.rad2deg(np.arctan(abs(ty).max()))*2)
    reqD=2*np.rad2deg(np.arctan(max(np.max(abs(tx)),np.max(abs(ty))*16./9.)*np.hypot(16.,9.)/16.))
    hit,which,_=ray.intersects_location(np.repeat(lens[None,:],len(d),axis=0),d,multiple_hits=False)
    vis=np.ones(len(d),bool)
    if len(hit)>0:vis[which]=np.linalg.norm(hit-lens,axis=1)>np.linalg.norm(d[which],axis=1)-1.e-3
    out.append(dict(gap=w,plane=plane,aperture_from_pcb_centre=a,samples=len(vis),visible=int(vis.sum()),needed_horizontal=hf,needed_vertical=vf,needed_diagonal_16by9=float(reqD)))
 print('FOV:',len(out),'scenarios', 'max angles',max(r['needed_horizontal']for r in out),max(r['needed_vertical']for r in out),max(r['needed_diagonal_16by9']for r in out),'misses',sum(r['samples']-r['visible']for r in out))
 return out
