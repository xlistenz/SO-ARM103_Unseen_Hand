"""Fits for the stock SO-101 kit. Original frames (mm). No new purchased joints or electronics."""
from rig import *
@lru_cache(None)
def board(tol=.18):
 # Retain the official Seeed screw pattern. Rebuild the slide to key into basecap
 # along local -X. Lead-in on mating edges, printer clearance across the key.
 s=stock('board').cut(box(-10,10,-10,10,4,9))
 # The original mount assumes separate controller hardware which is not itemised
 # in the kit. Integrate the insulating bosses. Fit spare case screws from the PCB face.
 # Unchanged 16.5 x 21 pitch. 3.4 stand-off for solder tails, blind pilots with lead-ins.
 for x in [6.3667,22.8667]:
  for y in [-10.5,10.5]:
   plug=cz(4.15,x,y,-3.40,4.)
   s=s.fuse(plug).cut(cz(1.68,x,y,-3.5,2.1)).cut(cone(2.07,1.68,x,y,-3.40,-3.09))
 s=s.clean()
 hs=[3.78,5.45,6.94,7.54]
 hx=[7.94-tol,7.94-tol,9.00-tol,9.00-tol]
 hy=[8.04-tol,8.04-tol,9.08-tol,9.08-tol]
 def rail(h):
  return list(zip(h,hs))+list(zip(-A(h[::-1]),hs[::-1]))
 lug=prism(rail(hx),'y',-11,11).intersect(prism(rail(hy),'x',-11,11))
 lug=lug.cut(prism([(-11,4.88),(-5.0,10.88),(-11,10.88)],'z',4.,8.))
 return solid(s.fuse(lug).clean())
SHIFT_PLATE=T(.25,-.050,-.25)
@lru_cache(None)
def handle(tol=.24):
 # Keep the original tapered lock. Allow the jaw of the female slide to clear the as-designed
 # extrusion, including the pole of the small fillet. Leave the screw-seating face in place.
 s=stock('handle');z0,z1=37.12,41.85+tol
 ys=[4.733+(p-37.95)*math.tan(math.radians(18))+tol for p in [z0,z1]]
 hole=prism([(ys[0],z0),(ys[1],z1),(-ys[1],z1),(-ys[0],z0)],'x',-31,0)
 x=lambda z:-22.612+(z-41.85)*1.1111-1.62*tol
 window=prism([(x(z0),z0),(x(z1),z1),(1,z1),(1,z0)],'y',-7,7)
 s=s.cut(hole.intersect(window))
 return solid(s)
def basic(o,arm):
 o[arm+'02']=o[arm+'02'].withshape(board())
 o[arm+'02'].transform=o[arm+'02'].transform@SHIFT_PLATE
 if arm=='L':o['L51']=o['L51'].withshape(handle())
if __name__=='__main__':
 for label1,label2,s,t in [('board','basecap',board(),SHIFT_PLATE),('handle','roll',handle(),np.eye(4))]:
  t=inv(pinfo(label1)[2]@t)@pinfo(label2)[2]
  a=s;b=go(stock(label2),t)
  c=a.intersect(b)
  m=mesh(a)
  print(label1,pp(a),'mesh',m.is_volume,'common',sum(o.Volume() for o in c.Solids()),flush=True)
  print([pp(e) for e in sorted(c.Solids(),key=lambda p:-p.Volume())[:4]])
