"""Removable two-piece protective cable hoods. Cable is laid in from the side.
XY cross section coordinates about the centreline. z=0 on the flat land.
The right and left faces are rotations of the same section. All clips are PETG.
"""
from rig import *
HOOD_CX=(-2.5,30.5)
HALF=16.27
TAB=9.5
def cmatrix(part,side):
 # -1 servo, +1 camera
 return T(0,12 if part=='upper' else -32,side*(31.7 if part=='upper' else 30.2))@R('x',0 if side==1 else 180)
def mirrorpath(ps):return ps+[(-x,z) for x,z in ps[::-1]]
def pairprofile(ps,x0,x1):
 return [prism([(x*s,z) for x,z in ps],'x',x0,x1) for s in [-1,1]]
def strip(length=66,xmid=14):
 # shoulder under the straight route. At most 7.35 mm extra height at the tapered end.
 x1=xmid-length/2;x2=xmid+length/2
 profile=[(-10.08,-7.68),(10.08,-7.68),(4.91,.0),(4.91,1.71),(4.47,2.15),(3.40,2.15),(3.40,0.),(-3.40,0.),(-3.40,2.15),(-4.47,2.15),(-4.91,1.71),(-4.91,.0)]
 s=prism(profile,'x',x1,x2)
 return s
def sockets(centres=HOOD_CX,short=False):
 # 6 mm open pockets, directly reachable for support removal.
 profile=[(4.22,-.32),(6.9,-.32),(6.9,1.82),(4.91,1.56),(4.22,1.22)]
 tools=[]
 for c in centres:
  for a in ([0] if short else [-TAB,TAB]):tools+=pairprofile(profile,c+a-3.,c+a+3.)
 return tools
@lru_cache(None)
def cover(hook=4.70,mark='',short=False):
 # Lay the broad outer face on the bed. Arched tips in Z lock into the small lateral windows.
 # The four tab roots are isolated by radiused flexure slots; outward deflection is 4.91-hook.
 ps=[(5.13,.14),(6.39,.14),(6.39,6.95),(5.41,7.93),(-5.41,7.93),(-6.39,6.95),(-6.39,.14),(-5.13,.14),(-5.13,6.00),(-4.50,6.63),(4.50,6.63),(5.13,6.00)]
 half=7.35 if short else HALF
 s=prism(ps,'x',-half,half)
 # corner breaks on exposed rim
 edges=[e for e in s.Edges() if e.geomType()=='LINE' and abs(e.Length()-1.26)<.001 and abs(e.Center().z-.14)<.01]
 if edges:s=s.fillet(.94,edges)
 hooks=[];tools=[]
 for a in ([0] if short else [-TAB,TAB]):
  hooks+=pairprofile([(5.34,.14),(5.08,.14),(hook,.63),(hook,.88),(5.08,1.20),(5.34,1.20)],a-2.62,a+2.62)
  for x in [a-3.70,a+3.70]:
   # slots in both side walls, with radius 0.47 at the root
   tools.append(box(x-.47,x+.47,-7.,7.,-.1,5.67).fuse(cy(.94,x,5.67,-7,7)))
 s=s.fuse(*hooks).cut(*tools).clean()
 # small recessed icon on the top, can be identified without colour or a second filament
 if mark:
  if mark=='cam':
   s=s.cut(cz(5.15,0,0,7.53,8.2).cut(cz(3.10,0,0,7.45,8.35)))
  if mark=='bus':
   s=s.cut(*[box(-2.7,2.7,y-.47,y+.47,7.53,8.2) for y in (-1.97,0,1.97)])
 return solid(s)
@lru_cache(None)
def trimmed(p):
 s=stock(p)
 a=31.7 if p=='upper' else 30.2
 # Derive the old clip strip from the opposite fillet. A tangent planar trim would
 # leave tiny slivers of the stock inclined U-clips along the original blend.
 if p=='fore':
  trim=box(36.2,55.5,-49,-16,-40,-24.5)
  repl=box(36.2,55.5,-44,-20,-30.2,-24.5)
  repl=repl.fillet(5.,[e for e in repl.Edges() if abs(e.Length()-19.3)<.01 and e.Center().z< -30.])
 else:
  trim=box(32,54.7,-49,29,-39,-a+4.10)
  repl=s.mirror('XY').intersect(trim)
 return solid(s.cut(trim).fuse(repl).clean())
def route(s,part,arm):
 mats=[cmatrix(part,sd) for sd in ([-1] if arm=='L' else [-1,1])]
 # finish the reliefs on the assembled solid, so the source blends never fill the catches
 s=s.fuse(*[go(strip(),m) for m in mats])
 tools=sockets()
 s=s.cut(*[go(c,m) for m in mats for c in tools])
 return solid(s.clean())
def components(arm,part,shape):
 i,n,m=pinfo(part)
 id=arm+PRINTED[part]
 data={id:Part(id,part,i,m,shape)}
 for j,side in enumerate([-1] if arm=='L' else [-1,1]):
  for k,x in enumerate(HOOD_CX):
   ref=arm+str(i)+str(2+2*j+k)
   data[ref]=Part(ref,'CAM' if side==1 else 'BUS',i,m@cmatrix(part,side)@T(x,0,0),cover(mark='cam' if side==1 else 'bus'))
 return data
if __name__=='__main__':
 print('cap',pp(cover(mark='cam')),mesh(cover(mark='bus')).is_volume,flush=True)
 for p in ['upper','fore']:
  s=route(trimmed(p),p,'F')
  m=mesh(s)
  print(p,pp(s),m.is_volume,len(m.faces),flush=True)
  for k,d in components('F',p,s).items():
   if k[-1]=='0':continue
   a=go(d.shape,inv(pinfo(p)[2])@d.transform)
   c=s.intersect(a)
   print(k,sum(u.Volume() for u in c.Solids()),s.distance(a),flush=True)
