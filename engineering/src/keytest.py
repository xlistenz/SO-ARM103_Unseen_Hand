"""Alternative lug lengths, root treatments and fit ranges for the F61 test piece.
Each evaluates an independent shape on the same tooth and horn planes. No gear ratio change.
Rounded variants are analytic bounds; a blend shallower than a layer is not assumed printable."""
from drive import *
import gripper
from servo import horn
from geom import solid,mesh
DEPTHS={
 'base':(2.25,1.96,0.),
 'wide':(2.35,1.96,0.),
 'loose':(2.10,1.96,0.),
 'short':(2.25,1.36,0.),
 'medium':(2.25,1.60,0.),
 'stub':(2.35,1.36,0.),
 'round':(2.25,1.96,.10),
 'fillet':(2.25,1.36,.10),
 'lim':(2.35,1.36,.06)}
def inspect(tag,size=.34):
 d,h,r=DEPTHS[tag]
 s=gripper.pinion(lug=d,lug_depth=h,blend=r)
 assert s.isValid()
 h0=horn(True,True)
 iv=sum(m.Volume() for m in s.intersect(h0).Solids())
 assert iv<1.e-7,iv
 name='study_'+tag
 p=DIR/(name+'.brep');loc=DIR/(name+'_'+str(size)+'.npz')
 if not loc.is_file():
  s.exportBrep(str(p))
  for t in range(4):
   try:shape(p,size,retry=t);break
   except Exception as e:
    if t==3:raise
 with np.load(loc) as m:
  notes=pinion(size,tuple(m[k] for k in ['xyz','tet','vol']),d,h)
 for o in notes:
  o.update(name=tag,lug_od=d,lug_depth=h,fillet=r,overlap_mm3=iv,raw_Nm=2.*PR*.001/o['lugs']['raw_ratio'],
           area_Nm=2.*PR*.001/o['lugs']['patch_ratio'],p999_Nm=2.*PR*.001/o['lugs']['p999'])
 f=WG/('studies'+'/'+name+'_'+str(size)+'.json');f.parent.mkdir(exist_ok=True)
 save_json(f,notes)
 print('result',size,tag,[round(o['raw_Nm'],4) for o in notes],flush=True);gc.collect()
if __name__=='__main__':
 for k in sys.argv[2:]:inspect(k,float(sys.argv[1]))
