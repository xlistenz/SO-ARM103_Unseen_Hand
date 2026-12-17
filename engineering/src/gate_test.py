"""Projected keep-out for 74 mm rack locks before final B-rep reconstruction."""
from flower import *
import trimesh as tm
def check(v):
 a,P,F=frame(None,v)[0]
 m=limitmesh(P,F,3)
 cm=tm.collision.CollisionManager();cm.add_object('arches',m)
 print(v,len(colliding(m)),[round(cm.min_distance_single(tm.creation.box([4.2,5.,16.]).apply_translation([47.1,8.5*i,-5.])),3) for i in (-1,1)],flush=True)
if __name__=='__main__':
 for version in sys.argv[1:] or 'CEFGHJK':
  try:check(version)
  except Exception:traceback.print_exc()
