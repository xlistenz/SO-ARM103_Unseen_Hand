"""Finger and hand controls. All local mm dimensions. Windows stop short of contact,
dovetail, bore and counterbore volumes. End capture is by integral PETG, no hardware."""
from geom import *
from grove import Arbor
from intersect3 import colliding
from pathlib import Path
def stock(k):
 return cq.Shape.importBrep(str(TMP/'packet'/(k[0]+'_T')/(k+'.brep')))
def loop(profile,axis,x):
 a=np.insert(A(profile,float),axis,float(x),axis=1)
 e=cq.Edge.makeSpline([V(*p) for p in a],periodic=True)
 return cq.Wire.assembleEdges([e])
def aperture(profile,axis,start,end):
 w=loop(profile,axis,start)
 return cq.Solid.extrudeLinear(w,[],V(*(np.eye(3)[axis]*(end-start))))
def window(s,coords,axis,start,end,r=0):
 s=solid(s.cut(aperture(coords,axis,start-1.,end+1.)))
 if r:
  edges=[]
  for e in s.Edges():
   if not e.IsClosed() or e.geomType()!='BSPLINE':continue
   q=A(e.startPoint().toTuple())
   if np.min(np.abs(q[axis]-A([start,end])))<.0001 and np.linalg.norm(np.delete(q,axis)-A(coords[0]))<.0001:edges.append(e)
  assert len(edges)==2,len(edges)
  s=solid(s.fillet(r,edges))
 return s
def join(s,a):
 a.build(True);m=a.mesh(3)
 q=colliding(m)
 if len(q):print('overlap',len(q),m.triangles_center[q[:3]])
 assert not len(q)
 g=solid(a.solid())
 return solid(s.fuse(g))
def grip(s,version):
 coords=[(-18.4,51.8),(-23,50.4),(-30,52.6),(-38,57.9),(-46.5,61.4),(-58,64.5),(-72,68),(-80.7,71.1),(-82,74.3),(-78.7,79.4),(-72,86.1),(-61,84.45),(-52,81.2),(-43,75.6),(-33,68.45),(-24,62.0),(-18,57.7)]
 if s is not None:s=window(s,coords,1,-12.5,12.5,1.23)
 if version=='0':return s
 a=Arbor()
 def dot(name,x,y,z,r):a.node(name,(-x,y,z),r)
 # The fork tips embed in retained peripheral rails. A slight phase shift
 # between the two faces keeps side and oblique silhouettes legible.
 if version=='A':
  for n,x,y,z,r in [('h',16,4,55,2.5),('m',28,1,58.6,2.48),('a',30,-6,50.4,2.45),('n',41,-2,66,2.58),('b',35,-5.2,72.4,2.42),('c',47,6,59.1,2.62),('o',55,2,73.5,2.53),('d',56,-4.9,85,2.4),('p',69,-2,75.6,2.42),('e',72,-5,65.4,2.52),('f',75,6,87.8,2.42),('g',84.9,1,72.5,2.44)]:
   dot(n,x,y,z,r)
  for u,v in ['hm','am','mn','nb','nc','no','do','op','ep','fp','gp']:a.edge(u,v,(.5,1.72))
 else:
  for n,x,y,z,r in [('a',16,-4.3,54.6,2.6),('b',28,-3.5,48.9,2.38),('c',32,4.2,69.85,2.4),('d',44,4.6,58.35,2.48),
   ('e',49,-4.5,82.5,2.4),('f',62,-4.3,63.5,2.42),('g',65,4.6,87.55,2.4),('h',78,4.5,67.7,2.36),('i',84,-3.5,79.0,2.52),
   ('j',26,1,57.2,2.4),('k',37.1,-1,63.2,2.35),('l',46.6,1.2,68.8,2.38),('m',56.7,-1,73.6,2.42),('n',67.2,1.5,76.1,2.38),('o',75.6,-2.8,76.6,2.38)]:
   dot(n,x,y,z,r)
  for u,v in ['aj','bj','jk','ck','kl','dl','el','lm','fm','mn','gn','no','ho','io']:
   a.edge(u,v,(.5,1.69 if (u in 'abcdefghi') else 1.86))
 return [a] if s is None else join(s,a)
def trigger(s,version):
 rot=R('z',116.)
 s=solid(go(s,rot))
 rim=.38
 if version=='A':
  holes=[[(11.95,-.2),(12.55,-3.25),(15.2,-4.05),(17,-2.65),(17.3,.05),(16.75,2.5),(14.1,3.2),(12.2,1.85)],
         [(6.15,6.4),(7.82,4.53),(10.2,4.37),(13.76,5.65),(17.75,8.4),(16.65,9.67),(10.2,9.18),(7,8.28)]]
 else:
  holes=[[(12.05,-.43),(13.2,-2.89),(16.56,-3.32),(17.18,-.5),(16.6,2.31),(14.15,2.93),(12.5,1.93)],
         [(6.17,6.72),(7.28,5.2),(10.1,4.12),(12.7,4.88),(17.46,6.02),(18.61,8.28),(16.45,9.55),(11.15,9.32),(7.8,8.65)],
         [(5.73,-7.35),(7.69,-5.89),(10.04,-5.73),(12.93,-6.23),(13.65,-7.16),(12.32,-9.31),(9.2,-9.86),(6.13,-8.9)]]
 if version=='A':holes.append([(5.5,-7.77),(7.25,-6.1),(9.63,-6.14),(12.54,-7.69),(12.9,-9.32),(11.33,-9.75),(7.22,-9.48)])
 for coords in holes:s=window(s,coords,2,0.,6.,rim)
 return solid(go(s,inv(rot)))
def finger(s,version):
 if s is not None and version in ('C','D'):
  # Both outer rails keep a continuous rim from bushing shoulder to pad.
  # Oval side ports are bounded by the minimum wall at the upper taper.
  for p in [
    [(14.15,.45),(14.65,-1.92),(16.72,-2.92),(19.44,-2.33),(21.08,.25),(20.22,2.55),(18.27,3.13),(15.55,2.6)],
    [(26.45,1.37),(27.18,-.73),(29.5,-.91),(32.85,.67),(34.3,2.34),(33.2,4.18),(30.26,4.38),(27.72,3.54)],
    [(37.42,3.3),(38.55,2.02),(40.69,2.21),(43.58,3.82),(42.78,5.03),(39.81,5.02),(37.85,4.47)]
  ]:
   s=solid(s.cut(aperture(p,0,-28,28)))
   ref=A(p[0])
   ribs=[e for e in s.Edges() if e.IsClosed() and e.geomType()=='BSPLINE' and np.linalg.norm(A(e.startPoint().toTuple())[1:]-ref)<.0001]
   if len(ribs)==4:s=solid(s.fillet(.37,ribs))
 a=Arbor()
 def node(n,x,y,z,r):a.node(n,(x,y,z),r)
 # Upper cross-rib supports the unbroken inner palm pad. All root terminations
 # are in the outward cheeks, away from the rack and guide holes.
 if version=='A':
  node('p',0.,23.8,1.6,2.1)
  node('q',0.,34.8,8.0,1.97)
  a.edge('p','q',((0,29,4.56),1.56))
  for i,h in enumerate([-1,1]):
   j=str(i)
   node('a'+j,h*18.2,12.1,-.75,2.1)
   node('b'+j,h*13.62,30.2,3.7,1.88)
   node('c'+j,h*8.7,20.9,1.33,1.98)
   a.edge('a'+j,'c'+j,((h*12.9,18.3,.15),1.49))
   a.edge('b'+j,'c'+j,(.5,1.4));a.edge('p','c'+j,(.5,1.52))
 else:
  node('p',0.,21.35,1.88,2.1)
  node('q',0.,29.85,4.24,1.84)
  a.edge('p','q',((0,25.6,2.38),1.49))
  for i,h in enumerate([-1,1]):
   j=str(i)
   node('a'+j,h*18.54,10.44 if version in ('C','D') else 12.15,-.60,2.24)
   node('b'+j,h*(15.76 if version in ('C','D') else 14.37),23.9 if version in ('C','D') else 26.6,1.92 if version in ('C','D') else 2.22,2.03)
   node('c'+j,h*9.3,19.2,.75,1.91)
   node('d'+j,h*6.5,35.8,7.99,1.97)
   a.edge('a'+j,'c'+j,((h*13.45,16.62,-.38),1.54))
   a.edge('b'+j,'c'+j,(.56,1.44));a.edge('p','c'+j,(.5,1.54))
   a.edge('q','d'+j,((h*3.33,32.54,5.46),1.48))
 if s is not None:s=join(s,a)
 if version in ('C','D'):
  b=Arbor()
  b.node('crest',(0.,43.,4.94),1.59)
  for i,h in enumerate([-1,1]):
   j=str(i);b.node('r'+j,(h*11.3,35.92,1.93),1.72)
   b.node('u'+j,(h*4.22,53.25,7.24),1.41)
   b.edge('r'+j,'crest',((h*5.68,39.2,3.33),1.32))
   b.edge('u'+j,'crest',((h*2.11,47.24,5.42),1.36))
  if s is None:return [a,b]
  s=join(s,b)
 return s
def leaflet(k,s,version):
 work={'L51':grip,'L60':trigger,'F62L':finger,'F62R':finger}
 return work[k](s,version)
def test(key):
 k=key[:-1]
 s=stock(k)
 print(key,'initial',s.Volume(),flush=True)
 ss=leaflet(k,s,key[-1])
 print(key,'net',ss.Volume(),ss.isValid(),len(ss.Faces()),flush=True)
 dest=TMP/'cages'/key
 ss.exportBrep(str(dest)+'.brep')
 m=mesh(ss);q=colliding(m)
 print(key,len(m.faces),m.is_volume,m.body_count,m.euler_number,'collisions',len(q),m.bounds,flush=True)
 if len(q):print(m.triangles_center[q[:2]])
 np.savez_compressed(str(dest)+'.tri.npz',V=m.vertices,F=m.faces)
if __name__=='__main__':
 import sys,traceback
 for key in sys.argv[1:]:
  try:test(key)
  except Exception:traceback.print_exc()
