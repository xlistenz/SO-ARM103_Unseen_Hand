"""Screen changes to Q21's crop boundary while retaining the actual weakest neck."""
from build import *
from ytest import real
from geom import mesh
from islands import review
from intersect3 import colliding
def run(folder):
 folder.mkdir(exist_ok=True)
 objs=[];keys=[]
 for ix,left in enumerate([-18.,-19.75,-21.8,-25.5,-27.45,-29.8,-31.5,-33.]):
  s=real('F30',(left,10.,-33.,-19.95,-32.,31.));key='Q21'+str(ix);keys.append(key)
  u=DIRS['-y']
  m=mesh(s).apply_transform(u);assert m.is_volume
  print(key,left,m.volume,len(colliding(m)),flush=True)
  cfg=profile('load',True,outer_wall_speed='35,35',inner_wall_speed='56,56',outer_wall_acceleration='900,900')
  objs.append(dict(name=key,mesh=m,xy=(48.+53*(ix%4),170.-85*(ix//4)),settings=cfg,source=u))
 plates=[('Crop comparison',objs)]
 plate_check(plates)
 save_json(folder/'centers.json',pack(folder/'input.3mf',plates))
 studio(folder,'input.3mf','saved.3mf',prefix='save')
 studio(folder,'saved.3mf','sliced.3mf',0)
 audit(folder,'sliced.3mf',save_paths=True)
 review(folder,keys)
if __name__=='__main__':run(TMP/'edge_q21')
