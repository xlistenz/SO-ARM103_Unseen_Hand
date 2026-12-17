"""Cropped ACTUAL F20 and F40 joint ends for low-cost, unpowered, unloaded fit checks.
T20 has one backing web beyond the swept housing, to hold the two cropped ends together.
Never fit a test piece to a live robot. Local part and plate frames match production.
"""
from packet import *
from geom import cq,go,mesh,box,solid,bounds
from printaxis import DIRS,score
from functools import lru_cache
from insertpath import placed,probe
from arrival import project,basis,clash
from horns import tools_fit
from casefix import selftest
@lru_cache(None)
def sample(code):
 key='F'+code[1:]
 p='upper' if code=='T20' else 'wrist'
 ref=pinfo(p)[2];s=cq.Shape.importBrep(str(cachepath('F','final')/(key+'.brep')))
 if p=='upper':
  crop=box(-21.,15.,-19.,14.,-20.,55.)
  t=s.copy().intersect(go(crop,inv(ref)))
  tie=box(-21.,-16.8,4.65,12.0,-6.1,42.5)
  # Two recessed tick marks indicate the shoulder sample.
  for z in [16.2,20.2]:tie=tie.cut(box(-21.20,-19.97,6.10,10.55,z-.67,z+.67))
  z=t.fuse(go(tie,inv(ref)))
  ori=DIRS['y']
 else:
  # Stop before the roll servo. Retain the proximal web and flat bed face.
  crop=box(-21.,21.,-25.30,16.,-16.,56.)
  z=s.copy().intersect(go(crop,inv(ref)))
  ori=R('z',90)@DIRS['-x']
 try:g=solid(z.clean())
 except AssertionError:g=solid(z)
 assert tools_fit(p,g)<.00001
 return g,ori
def verify(code):
 g,ori=sample(code)
 data=installed('F');q=[0,0,0,0,2.789,41.475]
 ns,d=placed(data,q)
 key='F'+code[1:];i=data[key]['node']
 dy=[0.,0.,1.] if i==2 else [1.,0.,0.]
 mw=mesh(g)
 assert mw.is_volume
 world=mw.copy().apply_transform(ns[i]@data[key]['tr'])
 M=basis(dy)
 xx=project(world,M,True);pair={}
 labels=['FM'+str(i)+s for s in ('','H','I')]+['FJ'+str(i)+'Z']
 for k in labels:
  check=clash(xx,project(d[k],M,False))
  assert check is None,(code,k,check)
  pair[k]=probe([world],[d[k]],dy,.12)
 s=score(mw,ori)
 result=dict(name=code,reference=key,local_to_plate=ori,assembly_translation_out=dy,faces=len(mw.faces),volume=g.Volume(),watertight=bool(mw.is_volume),print_score=s,axial_probe=pair,projected_blockages=0)
 print(code,round(g.Volume(),1),bounds(g),np.round(s,1),pair,flush=True)
 return result
if __name__=='__main__':
 for code in ['T20','T40']:verify(code)
