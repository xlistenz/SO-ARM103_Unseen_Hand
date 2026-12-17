"""OCCT second opinion on flagged triangle contacts only, not a claim of print clearance.
Positions are offsets in mm along the outward approach. A_i has a double-contact
arc which can have nonidentical triangulation chords. Servo faces are coincident
to within 0.00002 mm in the source CAD. Log any nonzero sliver and thickness.
"""
from arrival import *
from geom import go,cq
from servo import housing
from cache_step import bounds as aabb
def examine(arm,spacing=1.5):
 s=text_json(OUT/('insertion_'+arm+'.json'))
 data=installed(arm);ns=fk(Q)
 @lru_cache(None)
 def part(k):
  p=data[k]
  if p['group']=='motor':b=housing()
  elif p['group']=='PETG':b=cq.Shape.importBrep(str(cachepath(arm,'final')/(k+'.brep')))
  else:raise KeyError(k)
  return go(b,ns[p['node']]@p['tr'])
 result={}
 for group in s['steps']:
  e=AX[group['from_axis']]
  for pair,alert in group['mesh_flags'].items():
   h=alert['projected_axial_block_mm']
   vals=sorted(set(np.round(np.r_[0.,.08,.24,.48,1.2,np.arange(spacing,h,spacing),.50*h,h-.08,h],5)))
   i,j=pair.split('/')
   u,v=part(i),part(j)
   rows=[]
   for off in vals:
    if off<0:continue
    inter=go(u,T(off*e)).intersect(v).Solids()
    vol=sum(z.Volume() for z in inter);thin=max([np.min(np.diff(aabb(z),axis=0)) for z in inter],default=0.)
    rows.append(dict(offset=off,common_mm3=vol,thin_extent_mm=thin,pieces=len(inter)))
   peak=max(q['common_mm3'] for q in rows);thick=max(q['thin_extent_mm'] for q in rows)
   result[pair]=dict(max_sampled_mm3=peak,max_minor_extent_mm=thick,samples=rows,classification='no common solid in CAD samples' if peak<1.e-8 else 'nominal mating contact, retain for physical fit test' if thick<.001 and peak<.01 else 'review')
   print(pair,len(rows),peak,thick,result[pair]['classification'],flush=True)
   save_json(OUT/('insertion_CAD_'+arm+'.json'),result)
if __name__=='__main__':
 for a in sys.argv[1]:examine(a,float(sys.argv[2]) if len(sys.argv)>2 else 1.5)
