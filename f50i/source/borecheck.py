"""Clearance screen for F50's inherited eight inclined bores after slicing.
Conservative XY lower bounds from extruded round-cap segments, queried along the
assembly's G.Z direction. Probes nominal bodies only, not thread material or shrink.
"""
from carrier_specs import *
def audit(folder):
 base=TMP/folder
 ref=next(iter(j(base/'centers.json').values()))
 q=inv(A(ref['source']))@T(ref['bed_to_mesh'])
 name=next(iter(j(base/'centers.json')))
 rot=q[:3,:3]
 assert np.allclose(rot,R('x',ANGLE)[:3,:3])
 def prep(paths):
  a=paths.astype(np.float64)
  mid=pts(q,a[:,:3])
  half=(a[:,3:5]*.5)@rot[:,:2].T
  ht=a[:,6]*.5;radius=a[:,7]*.5
  length=np.abs(half)+radius[:,None]*np.linalg.norm(rot[:,:2],axis=1)[None,:]+ht[:,None]*np.abs(rot[:,2])[None,:]
  return mid,half,radius,ht,length
 elem=prep(np.load(base/'paths'/(name+'.npy')))
 supp=prep(np.concatenate([np.load(p)for p in (base/'paths').glob('*Support*.npy')]))
 theta=np.deg2rad(np.arange(0.,360.,.25))
 unit=A([np.cos(theta),np.sin(theta)])
 nuv=np.linalg.norm(rot[:2,:2].T@unit,axis=0);nn=np.abs(rot[:2,2]@unit)
 def gap(src,xy,lo,hi,pad,refine=False):
  mid,half,radius,ht,length=src
  f=np.all(np.abs(mid[:,:2]-xy)<=length[:,:2]+pad,axis=1)&(mid[:,2]+length[:,2]>=lo)&(mid[:,2]-length[:,2]<=hi)
  indices=np.where(f)[0]
  if not len(indices):return None
  result=[]
  for start in range(0,len(indices),384):
   k=indices[start:start+384]
   d=(mid[k,:2]-xy)@unit-np.abs(half[k,:2]@unit)-radius[k,None]*nuv
   # Rectangular cap in the layer thickness is a superset of common bead models.
   flat=np.amax(d-ht[k,None]*nn,axis=1)
   rounded=np.amax(d-ht[k,None]*(1.-nuv),axis=1)
   result.append(np.stack([flat,rounded],axis=1))
  m=np.vstack(result)
  if refine:
   # A separating plane with tilt lambda isolates the z-slab occupied by a head.
   # For ANY theta, lambda a valid lower bound is
   # min_{p in extrusion} dot((u,lambda),p-[xc,yc,0]) - max(lambda*lo,lambda*hi).
   # Only paths crossing an end plane can need this refinement. Optimize lambda
   # by concavity; finite sampling can only make the screen more conservative.
   test=(mid[indices,2]+length[indices,2]>hi)|(mid[indices,2]-length[indices,2]<lo)
   for kind in [0,1]:
    for ii in np.argsort(m[:,kind]):
     if not test[ii]:break
     i=indices[ii]
     u=unit[:,::2]
     pre=(mid[i,:2]-xy)@u;hd=half[i,:2]@u
     def func(t):
      sr=np.hypot(u[0],cc*u[1]+ss*t)
      vertical=np.abs(-ss*u[1]+cc*t)
      horizon=np.hypot(1.,t)
      d=pre+t*mid[i,2]-np.abs(hd+t*half[i,2])-np.maximum(t*lo,t*hi)
      if kind==0:return d-radius[i]*sr-ht[i]*vertical
      return d-(radius[i]-ht[i])*sr-ht[i]*horizon
     l=np.full(pre.shape,-10.);r=-l.copy()
     for it in range(25):
      l1=(2*l+r)/3;r1=(2*r+l)/3
      up=func(l1)<func(r1)
      l=np.where(up,l1,l);r=np.where(up,r,r1)
     m[ii,kind]=max(m[ii,kind],np.max(func((l+r)*.5)))
     if m[ii,kind]<np.min(m[np.logical_not(test),kind],initial=np.inf) and np.min(m[:,kind])==m[ii,kind]:break
  where=indices[np.argmin(m[:,0])]
  return dict(slab_diameter_lower_mm=float(2*m[:,0].min()),rounded_estimated_D_mm=float(2*m[:,1].min()),index=int(where),feature_center_G_mm=mid[where].round(4),slab_zspan=(mid[where,2]+np.array([-1,1])*length[where,2]).round(5))
 probes=[]
 for sign in [-1,1]:
  for ysign in [-1,1]:
   probes.append(('J5 M3',4.95*sign,4.95*ysign,-65.,-35.,3.34,3.))
   probes.append(('J5 head path',4.95*sign,4.95*ysign,-57.9,-35.,6.50,5.7))
  for y in [8.30,32.75]:
   probes.append(('F6 PA2',10.25*sign,y,-65.,-35.,2.4,2.))
   probes.append(('F6 head path',10.25*sign,y,-65.,-40.60,4.2,3.9))
 probes.append(('J5 central shaft',0.,0.,-65.,-44.95,4.15,3.4))
 checks=[]
 for what,x,y,z0,z1,nom,probe in probes:
  row=dict(name=what,xy_mm=[x,y],z_range_mm=[z0,z1],nominal_bore_mm=nom,probe_D_mm=probe)
  e=gap(elem,[x,y],z0,z1,nom/2.+.49,True)
  s=gap(supp,[x,y],z0,z1,nom/2.+.49)
  assert e is not None
  row.update(body=e,possible_support_in_probe=bool(s and s['slab_diameter_lower_mm']<probe))
  print(what,x,y,round(e['slab_diameter_lower_mm'],4),round(e['rounded_estimated_D_mm'],4),probe,row['possible_support_in_probe'],e['slab_zspan'],flush=True)
  if 'head path' in what:
   profile=[]
   for relief in [.28,.20,.16,.12,.08,.04,0.]:
    start,end=(-65.,-40.-relief)if 'F6' in what else (-58.48+relief,-35.)
    r=gap(elem,[x,y],start,end,nom/2.+.49,True)
    profile.append([relief,float(r['slab_diameter_lower_mm']),float(r['rounded_estimated_D_mm'])])
   print('seat',x,y,np.asarray(profile).round(3).tolist(),flush=True)
   row['head_path_at_seat_relief_mm__slab_D__rounded_D']=profile
  checks.append(row)
 return dict(scope='G coordinates. 0.25 degree planar support sampling of each road footprint around the bore centre. Only axial-overlap segments included. Optimized separating planes clip footprint to the specified axial interval. Slab lower bound assumes ideal rectangular-height beads at commanded widths. Main head-path checks stop 0.58 to 0.60 mm before the seat. Profiles approach the seat. Probe sizes are illustrative. Does not test seating flatness, actual screw, preload, sag or dimensional error.',folder=folder,results=checks)
if __name__=='__main__':
 for folder in sys.argv[1:]:save(TMP/folder/'bores.json',audit(folder))
