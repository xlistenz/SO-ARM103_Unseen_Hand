"""Integral table feet and spatial truss for both bases. Preserve the original trunk.
The table surface is local y=0. The two clamp landings are at y=17.50.
The two circular apertures per side correspond to unused factory positions.
"""
from leaf import *
from grove import cc,brep,limitmesh
from pathlib import Path
import sys,time
def cutout(s,new=True):
 # The attachment ears, plug reliefs and spool of the cable recess remain unmodified.
 contour=[(22.87,-21.),(22.87,8.9),(15.32,21.4),(15.32,49.95),(16.2,55.82),(16.2,80.),(68.,80.),(68.,-21.)]
 if new:contour=[(22.87,-21.),(22.87,7.44),(12.95,21.88),(10.22,24.36),(9.40,25.92),(9.40,77.),(68.,77.),(68.,-21.)]
 tools=[prism(A(contour)*[h,1.],'y',-4.,18.12) for h in (-1,1)]
 s=s.cut(*tools)
 v=sorted(s.Solids(),key=lambda t:-t.Volume())
 print('central',[(o.isValid(),round(o.Volume())) for o in v],flush=True)
 return solid(v[0])
def flank(tune=1.,new=True,meta=False):
 a=Arbor()
 def point(k,x,y,z,r):a.node(k,(x,y,z),tune*r)
 def edge(u,v,r=None,bow=(0.,0.,0.)):
  if r is None:a.edge(u,v)
  else:a.edge(u,v,((np.mean([a.nodes[u][0],a.nodes[v][0]],axis=0)+A(bow)),tune*r))
 for side in [0,1]:
  t=str(side);y=2.12 if not side else 14.24
  l=1. if side else -1.
  def node(k,x,z,r,b=0):point(t+k,x,y+b,z,r)
  def e(k,h,r=None,b=0,c=0):edge(t+k,t+h,r,[b,.18 if side else -.62,c])
  # Perimeter rails taper away from the clamping pad. Their vertices do
  # not line up in the normal projection of the two skins.
  node('a',38.62,12.15,3.72)
  node('b',48.45+.71*l,24.84+1.24*l,4.08)
  node('c',44.31-.78*l,38.83+.97*l,3.62)
  node('d',35.46-1.08*l,50.68-.60*l,3.76)
  node('e',31.58 if new else 28.55,58.87,3.41)
  node('f',26.27,11.7,3.54)
  node('g',25.52+.86*l,26.18+.72*l,3.25)
  node('h',18.18+.52*l,42.54+1.23*l,3.4,-.27)
  node('i',23.55 if new else 24.62,58.83,3.46)
  node('j',35.28+.93*l,23.77-.7*l,2.96,-.43)
  node('k',32.12-1.05*l,37.27+.44*l,3.24,-.65)
  node('q',15.5,22.,3.32,-1.1 if side else .8)
  if not new:node('r',14.1,34.85,3.01,-.56 if side else .6)
  e('a','b',3.07,1.32,-.73);e('b','c',2.88,1.35,.60);e('c','d',2.78,.23,.47);e('d','e')
  e('f','g',3.04,-1.1,-.43);e('g','h',2.71,-1.4,.5)
  e('h','i',2.84,-1.67,.28)
  e('g','q',2.83)
  if not new:e('h','r')
  e('a','j',2.34,-.3,-.23);e('g','j')
  e('k','c',2.57,.49,.83);e('j','k',2.4,1.4,-.75)
  e('h','k',2.49,.16,.65);e('k','d',2.51,-.96,.2)
 for l,h,r in [('b','b',3.13),('c','d',2.48),('g','g',2.97),('j','k',2.34)]:
  edge('0'+l,'1'+h,r,[.13,.25,.11])
 # Two broad spatial roots arch into the original shoulder supports. The clamp
 # shoe may approach along z, and the lid still has an unobstructed way out.
 for k,x,y,z,r in [('core',16.38,31.46,10.25,3.72),('arch',30.42,24.55,23.82,3.20),
   ('crest',17.8,21.85,11.79,3.17),('branch',39.38,19.24,31.35,2.88)]:
  point(k,x,y,z,r)
 edge('core','arch',3.72,[.14,1.47,.46])
 edge('crest','arch',2.79,[.11,-.68,.1])
 edge('arch','branch',2.84,[.12,-.28,1.13])
 edge('branch','1b',2.58)
 edge('branch','1c',2.16)
 edge('1g','arch',2.38)
 P,F=a.build(True)
 P+=.40*(cc(P,F)[0][:len(P)]-P)
 if meta:return a,P,F
 return P,F
def lands(new=True):
 pad=box(20.21,43.43,-.5,17.50,-15.98,16.28)
 ed=[e for e in pad.Edges() if abs(e.Length()-18.)<.01]
 pad=pad.fillet(5.21,ed)
 ed=[e for e in pad.Edges() if abs(e.Center().y-17.50)<.01]
 pad=pad.fillet(1.21,ed)
 eye=cy(17.34,27.776,62.275,-.50,17.50)
 eye=eye.fillet(1.74,[e for e in eye.Edges() if e.Center().y>17.41])
 # Web under the housing. The contoured beam covers any cut diamond tips along
 # the narrow central strip and captures the branch roots.
 rail=prism([(19.4,7.7),(23.83,9.2),(23.6,16.7),(18.73,23.21),(18.73,48.88),
     (17.74,52.30),(13.30,49.6),(11.91,46.36),(11.26 if new else 12.66,22.5)],'y',-.50,17.5)
 ed=[e for e in rail.Edges() if abs(e.Length()-18.)<.01]
 rail=rail.fillet(1.71,ed)
 ed=[e for e in rail.Edges() if e.Center().y>17.41]
 rail=rail.fillet(1.6,ed)
 return pad,eye,rail
def corecheck(scale,new=True):
 P,F=flank(scale,new)
 m=limitmesh(P,F,3);co=colliding(m)
 print('network',round(m.volume),len(co),'pairs',m.bounds.round(2),flush=True)
 if len(co):
  print(np.unique(np.round(m.triangles_center[co[:,0]]/2,0)*2,axis=0)[:30])
  return None
 return P,F
def build(s,scale=.917,new=True):
 t=time.time()
 P,F=corecheck(scale,new)
 sk=solid(brep(P,F))
 forms=lands(new)
 print('lands',time.time()-t)
 foot=solid(sk.fuse(*forms))
 # Keep a flat, full-height landing under each clamp. Retain countersunk seats
 # and unworn screw axes. No extra fastener is required at these holes.
 tools=[box(0,65,-11.,0.,-16.,80.)]
 for x,z in [(31.75,-7.5),(27.776,62.275)]:
  h=16.94 if z<0 else 15.2
  bore=cy(5.,x,z,-2.,h)
  rise=cq.Solid.makeCone(2.50,5.95,3.45,(x,h,z),(0,1,0))
  tools.append(bore.fuse(rise))
 foot=solid(foot.cut(*tools))
 print('foot ready',time.time()-t,len(foot.Faces()),foot.Volume(),flush=True)
 mid=cutout(s,new)
 s=solid(mid.fuse(foot))
 print('1/2',time.time()-t,s.Volume(),flush=True)
 s=solid(s.fuse(foot.mirror('YZ')))
 print('full',time.time()-t,s.Volume(),flush=True)
 return s
def save(key,s):
 base=TMP/'cages'/key
 s.exportBrep(str(base)+'.brep')
 m=mesh(s,*( (.016,.12) if key[:3] in ('F40','L40') else () ));q=colliding(m)
 print('export',key,len(m.faces),m.is_volume,m.body_count,m.euler_number,m.volume,'collisions',len(q),m.bounds,flush=True)
 if len(q):print(m.triangles_center[q[:2]])
 np.savez_compressed(str(base)+'.tri.npz',V=m.vertices,F=m.faces)
if __name__=='__main__':
 scale=float(sys.argv[1])
 if len(sys.argv)==2:corecheck(scale)
 else:save(sys.argv[2],build(stock('L00'),scale))
