"""Repeat F61's unilateral DEFORMATION screening with the exact V-E and V-F STEP.
Only the circular patch radius is changed to include each actual lug surface.
No preload, face friction, hole positions, thermal effects or torque commands.
"""
import hashlib
import gc
from sharing import *
from threadpoolctl import threadpool_limits
def run(k,size,signs):
 d={'VE':2.10,'VF':2.35}[k]
 p=next(Path('04_cad/STEP_options').glob(k+' - *.step'))
 spec=next(q for q in json.loads(Path('04_cad/production_parts.json').read_bytes())['items'] if q['code']==k)
 assert hashlib.sha256(p.read_bytes()).hexdigest()==spec['step_sha256']
 tag=spec['step_sha256'][:12]
 out=DIR/(p.stem+tag+'_'+str(size)+'.npz')
 if not out.exists():
  for retry in range(4):
   try:shape(p.resolve(),size,tag=tag,retry=retry);break
   except Exception:
    if retry==3:raise
 mesh=np.load(out)
 x=mesh['xyz'];t=mesh['tet'];V=mesh['vol']
 assert abs(x[:,2].min()+1.96)<1e-5 and abs(x[:,2].max()-8)<1.e-5
 foot=x[(x[:,2]<-.1)&(x[:,2]>-1.66)&(x[:,0]>5.65)]
 err=np.hypot(foot[:,0]-7,foot[:,1]).max()-d/2
 assert abs(err)<.00005 and V.min()>0
 data={'id':k,'lug_diameter_mm':d,'step':p.as_posix(),'sha256':spec['step_sha256'],'archive_sha256':spec['project_sha256'],
       'lug_radius_error_mm':float(err),'fem_vol_mm3':float(V.sum()),'min_mesh_quality':float(mesh['quality'].min())}
 for sign in signs:
  calc(size,sign,d,(x,t,V),data)
  gc.collect()
if __name__=='__main__':
 with threadpool_limits(limits=1):
  for size in [.34,.27]:
   for k in (sys.argv[1:] or ('VE','VF')):
    run(k,size,(-1,) if size==.34 else (-1,1))
    gc.collect()
