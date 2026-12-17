"""PETG scale checks on an independent Studio plate. One set flat with controlled
bottom relief, one set rising through layers, plus 1:1 crops of the actual printed region."""
from geom import *
from printaxis import DIRS
import math,sys
def bulb(center,d):
 return cq.Solid.makeSphere(d*.5,tuple(center),(0,0,1),-90.,90.)
def trial(d,lift):
 # Three circular arms intersect equal-gauge gauge sections. A flat chord
 # 0.30 mm above the tangent facilitates printing of the horizontal bars.
 # Root pad and distal tabs allow comparison after removal from the bed.
 z=d*.5-.30
 root=np.array([-18.,0.,z]);mid=np.array([-.45,0.,z])
 stem=cyl(d,root,mid)
 zadd=9.0 if lift else 0.
 ends=[]
 for h in (-1.,1.):
  p=mid+[17.65,h*10.8,zadd if h==1. else 0.]
  sep=p-mid
  seg=cyl(d,mid-sep*.075,p)
  ends.extend([seg,bulb(p,d)])
 s=solid(stem.fuse(*ends,bulb(mid,d+.44)).clean())
 s=solid(s.intersect(box(-25.,22.,-16.,16.,0.,20.)))
 pad=box(-24.,-14.,-6.4,6.4,0.,4.3)
 pad=pad.fillet(1.78,[e for e in pad.Edges() if abs(e.Length()-4.3)<1.e-5])
 q=int(round((d-2.4)/.8))+1
 for j in range(q):
  a=-19.+(j-.5*(q-1))*2.12
  pad=pad.cut(box(a-.5,a+.5,-4.84,-2.76,3.36,5.))
 return solid(pad.fuse(s).clean())
def real(k,b):
 import finish
 u=finish.ready(k)
 pieces=u.intersect(box(*b)).Solids()
 by=sorted(pieces,key=lambda s:-s.Volume())
 print(k,'fragments',[round(i.Volume(),2) for i in by],flush=True)
 return solid(by[0])
def group():
 for j,up in enumerate((False,True)):
  for i,d in enumerate((2.4,3.2,4.0)):
   key=('Q18' if up else 'Q17')+'ABC'[i]
   yield key,('Slope' if up else 'Flat')+' Y '+str(d),trial(d,up),DIRS['z'],'load',up
 # Rectangular cut ends left square to indicate actual material thickness.
 for key,name,k,b,orient,mode in cuts():
  yield key,name,real(k,b),DIRS[orient],mode,True
def cuts():
 yield 'Q19','Finger branch 1x','F62R',(-23.,23.,22.,70.,-7.,11.),'-z','bearing'
 yield 'Q20','Upper root 1x','F20',(-27.,12.,-.15,13.85,3.5,32.4),'y','load'
 # Extending to -29.8 retains the approach into both roots. At -24 a face
 # appeared at the second layer, leaving a 7.74 mm overhanging wall line.
 yield 'Q21','Forearm fork 1x','F30',(-29.8,10.,-33.,-19.95,-32.,31.),'-y','load'
if __name__=='__main__':
 from intersect3 import colliding
 for key,name,s,u,mode,f in group():
  m=mesh(s);m.apply_transform(u)
  print(key,name,len(m.faces),m.is_volume,m.body_count,m.extents.round(2),len(colliding(m)),m.volume,flush=True)
