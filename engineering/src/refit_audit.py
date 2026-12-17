"""Independent continuous interval test on both affected cover/cable pairs.
Lengths are mm. The d5 representation interpolates a polyline at each angle.
This tests that model only, not a tolerance stack, a sensor or a physical wire.
"""
from rangecheck import *
from loftwire import folder,vec,BUS
from collections import Counter
import time,os,math
TEST=Path('02_mechanism/routes')
def guard(a,key,target=.325):
 import hashlib
 t0=time.time();yaw=(key=='12b');cover=a+('23' if yaw else '32')
 file=folder(a,key,'d5')
 raw=np.load(file);X=raw['p'];theta=raw['a'];score=raw['score']
 baseline=TEST/'before_refit'/file.name
 P0=np.load(baseline)
 assert np.array_equal(P0['a'],theta) and np.array_equal(P0['score'][:,2],score[:,2])
 assert max(vec((X-P0['p'])[:,[0,-1],:]).ravel())<1.e-7
 assert not score[:,6].any() and max(score[:,3])<.04 and min(score[:,4])>6.65
 assert np.allclose(theta[1:]-theta[:-1],.5)
 p=cachepath(a,'final')
 mesh=np.load(p/(cover+'.npz'));solid=tm.Trimesh(mesh['V'],mesh['F'],process=False)
 tr=A(text_json(p/'manifest.json')[cover]['tr']);solid.apply_transform(tr);obj=Item(solid)
 # Yaw case: express in the moving shoulder frame before J2 pitch, then apply inverse pitch.
 # A linear segment rotated by angle delta departs from its chord by <= sup |f''|/8.
 err=0.
 if yaw:
  T1=inv(J[1]);T2=inv(J[2])
  original=np.stack([pts(T1,u) for u in X])
  span=np.deg2rad(np.diff(theta).max())
  err=float((span**2*vec(original[:,:,:2]).max()+2*span*vec(np.diff(original[:,:,:2],axis=0)).max())/8)
  Y=np.stack([pts(T2@R('z',-v),u) for u,v in zip(original,theta)])
  for index,el in [(0,-82.),(len(Y)//2,-17.),(len(Y)-1,78.)]:
   ns=fk([theta[index],el])
   assert np.allclose(pts(inv(ns[2])@ns[0],X[index]),pts(R('z',-el),Y[index]))
 else:Y=X
 # Start with rectangles of the integer yaw and half degree pitch grid.
 pitch=(-82.,78.) if yaw else (0.,0.)
 stats=Counter();weak=[];low=[];nearest=[1.e9,None];nodes=0
 def test(i,j,v,w,lev):
  nonlocal nodes
  nodes+=1
  if nodes%20000==0:print(a,key,nodes,len(low),len(weak),round(time.time()-t0,1),flush=True)
  # Use continuous boxes. The first range is in units of half-degree knot spacings.
  t=(i+j)*.5;u=(v+w)*.5
  def pt(t):
   z=min(len(Y)-2,int(t));return Y[z]+(t-z)*(Y[z+1]-Y[z])
  cen=pt(t)
  err_i=np.maximum(vec(pt(i)-cen),vec(pt(j)-cen))
  if math.ceil(i)<=math.floor(j):
   err_i=np.maximum(err_i,vec(Y[math.ceil(i):math.floor(j)+1]-cen).max(0))
  err_j=vec(cen[:,:2])*(2.*np.sin(np.deg2rad((w-v)/4)))
  pad=err_i+err_j+err+1.e-6
  q=pts(R('z',-u),cen) if yaw else cen
  # Use a conservative bound on each segment by inflating its two endpoints.
  # AABB exclusion is independent of the triangle distance routine.
  radii=BUS+np.maximum(pad[:-1],pad[1:])
  boxsep=np.maximum((obj.b0-np.maximum(q[1:],q[:-1])).max(1),(np.minimum(q[1:],q[:-1])-obj.b1).max(1))
  candidates=np.flatnonzero(boxsep<=radii+target)
  ok=True;minn=target+1.;at=None
  if len(candidates):
   # Try near the middle of each group first. A failing bound is subdivided.
   ix=candidates[np.argsort((boxsep-radii)[candidates])]
   for h in ix:
    direction=q[h+1]-q[h];len0=math.sqrt(direction@direction);z=direction/len0
    normal=np.array([0.,-z[2],z[1]]) if abs(z[0])<.8 else np.array([z[2],0.,-z[0]])
    normal/=math.sqrt(normal@normal)
    mat=np.stack([normal,np.cross(z,normal),z],1)
    cen_h=(q[h+1]+q[h])*.5
    # Distance of a radius 1.60 capsule reduced by the bound on displacement.
    p=fcl.CollisionObject(fcl.Capsule(BUS,len0),fcl.Transform(mat,cen_h))
    val=gap(p,obj.o)
    stats['capsule_triangle_queries']+=1
    bound=val+BUS-radii[h]
    if val<nearest[0]:nearest[:]=[float(val),[float(theta[0]+t*.5),float(u),int(h)]]
    if bound<minn:minn=float(bound);at=int(h)
    if bound<target:ok=False;break
  if ok:
   low.append([i,j,v,w,float(min(target,minn)),lev]);return
  wi=j-i;wj=w-v
  if (wi<.13 and wj<.13) or lev>=28:
   weak.append([i,j,v,w,minn,at]);return
  if (err_i[at]>=err_j[at] and wi>=.13) or wj<.13:
   test(i,t,v,w,lev+1);test(t,j,v,w,lev+1)
  else:test(i,j,v,u,lev+1);test(i,j,u,w,lev+1)
 test(0.,len(Y)-1,*pitch,0)
 area=sum((h[1]-h[0])*max(1.e-20,h[3]-h[2] if yaw else 1.) for h in low)
 total=(len(Y)-1)*((pitch[1]-pitch[0]) if yaw else 1.)
 valid=not weak and abs(area-total)<1.e-7
 stats.update(nodes=nodes,accepted_intervals=len(low),unresolved=len(weak))
 sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
 out=dict(arm=a,span=key,cover=cover,knot_samples=len(theta),decoupled_pitch=yaw,
    input_angle_deg=[theta[0],theta[-1]],pitch_deg=list(pitch) if yaw else None,
    old_sha256=sha(baseline),new_sha256=sha(file),cover_packet_sha256=sha(p/(cover+'.npz')),
    largest_path_shift_mm=vec(X-P0['p']).max(),length_target_mm=score[0,2],largest_length_error_mm=score[:,3].max(),
    bend_min_knots_mm=score[:,4].min(),largest_knot_jump_mm=vec(np.diff(X,axis=0)).max(),
    bound_target_mm=target,enclosed_fraction=area/total,verified=valid,unresolved=weak[:6],counts=dict(stats),
    yaw_chord_error_mm=err,nearest_probe_only=nearest,
    note='Radius 1.6 mm polyline with piecewise linear interpolation at 0.5 deg. Bounds are for this loop against this cover only. Sampled bend radii. No material, force, fit, wear or thermal guarantee.')
 print(cover,valid,dict(stats),'near',nearest,'error',err,'seconds',round(time.time()-t0,2),flush=True)
 save_json(TEST/('refit_'+cover+'.json'),out)
 return valid
if __name__=='__main__':
 assert all([guard(a,k) for a in sys.argv[1] for k in ['12b','45a']])
