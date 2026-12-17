from sapwood import *
from grove import cc
from intersect3 import colliding
def check(key,gauge=.8,n=1,plot=False):
 c=Branch(key[:3],key[3:],gauge)
 P,F=c.core()
 for deg in range(n):
  m=limitmesh(P,F,2);co=colliding(m)
  print(key,deg,'v',round(m.volume),'hits',len(co),'h',m.bounds[:,2].round(2),np.unique(np.round(m.triangles_center[co[:,0],0]/3)*3),flush=True)
  if deg==n-1 or len(co)==0:break
  P+=.70*(cc(P,F)[0][:len(P)]-P)
 c.a.points3=P
 c.save(TMP/'cages',key)
 if plot:
  from look import render
  g=c.a.mesh(3)
  for i,eye in enumerate([[.02,.01,1],[.32,.48,1],[.02,-1,.19]]):
   render((g.vertices,g.vertex_normals,g.faces),'51C7A6' if key[0]=='F' else '9274CD',eye,key+str(i),(820,625 if i<2 else 360),9)
 return c
if __name__=='__main__':
 for k in sys.argv[4:]:check(k,float(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]))
