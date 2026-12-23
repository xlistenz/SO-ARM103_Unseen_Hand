"""Reference sweep of F60 from +G.Z and static checks of oblique installed parts."""
from hardware import *
def check():
 # Sweep F60 as a rigid object against the camera and all new solid material.
 colliders={**casing(),**module(),**envelope(PITCH,2)}
 m=makeFCL(colliders)
 objs=['F60','F6servo18','metal','F65L','F65R']
 pieces={k:part(k) for k in objs}
 # All jaw sub-assemblies have Y or X separation. The relevant interference is between the new lens and F60.
 results={}
 for name,t in pieces.items():
  cand=sorted((float(np.linalg.norm(np.maximum(0.,np.maximum(mesh.bounds[0]-t.bounds[1],t.bounds[0]-mesh.bounds[1]))[:2])),nm) for nm,mesh in colliders.items())
  results[name]=dict(lower_XY_gap=cand[0][0],nearest=cand[0][1])
  if cand[0][0]<1.0:
   c=makeFCL({nm:colliders[nm]for d,nm in cand if d<3.})
   d0=max(m0.bounds[1,2] for m0 in colliders.values())-t.bounds[0,2]+2.5
   v=np.linspace(0.,max(d0,1.),max(4,int(math.ceil(max(d0,0.)/.50))+1))
   probes=[(c.min_distance_single(t,transform=T(0.,0.,z),return_name=True),float(z))for z in v]
   (val,other),delta=min(probes)
   results[name].update(checked=[k for d,k in cand if d<3.],nearest_mod=other,min_distance_mm=val,at_offset_z=delta,travel_z_mm=v[-1],samples=len(v),subset_lower_mm=val-np.diff(v).max()*.5,other_XY_min=min([d for d,k in cand if d>=3.]+[100.]))
  print(name,results[name],flush=True)
 save(TMP/'stack_sweep.json',dict(results=results,scope='Axial reference path only, moving from +G.Z toward installation. Comparison to new hardware at P28; existing hardware mating and harness not modelled.'))
if __name__=='__main__':check()
