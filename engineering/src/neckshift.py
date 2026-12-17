"""Check whether a lifted distal arc folds around the first split. All heights in mm."""
from sapwood import *
from grove import cc
from intersect3 import colliding
from throats import Shot,measure,curves,Polygon
def search(part,tag):
 g=Branch(part,tag,.835)
 P,F=g.core()
 for w in [0.,.36,.7,1.1,1.5,1.9,2.4,2.9]:
  x=P.copy()
  for _ in range(int(w)+1):
   r=np.hypot(x[:,0]+11.5,np.abs(x[:,1])-18.8)
   a=np.exp(-(r/6.75)**2)*np.clip((11.-x[:,2])/7.,0.,1.)*min(1.,w-_)
   x+=a[:,None]*(cc(x,F)[0][:len(x)]-x)
  m=limitmesh(x,F,2);ix=colliding(m)
  print(part,w,'hits',len(ix),flush=True)
  if len(ix):continue
  q=Shot(m)
  for line,f,l in curves(g.a,x,F):
   if line[2:4]!='o0' or line[-2:]!='i0' or line[1]!='0':continue
   sizes=[]
   for t in np.linspace(.08,.92,24):
    v=measure(q,f(t),f(t,1),False)
    if v:
     plane=A(v['at'])+A(v['rim'])@A(v['axis'])
     norm=A(v['axis'])[:,2];norm=norm/np.linalg.norm(norm)
     sizes.append((np.ptp(A(v['rim'])@norm)-max(-plane[:,2].min(),0.),plane[:,2].min()))
   if sizes:print(line,np.round(np.min(sizes,axis=0),3),np.round(np.max(sizes,axis=0),3),flush=True)
  if w>1.9:break
if __name__=='__main__':
 for k in sys.argv[1:]:search(k[:3],k[3:])
