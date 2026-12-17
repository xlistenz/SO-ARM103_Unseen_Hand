"""UH 01 | Follower tool. Carrying coordinates follow Robonine RB9.01.062.012.
Changes: kit-fastener carrier, adjustable bearing pilots, inner-ring washers, geared drive with four printed lugs.
See 01_inputs/102/HARDWARE-LICENSE.txt. All public dimensions are in mm.
"""
from geom import *
from frames import WRIST_TO_FRAME,FRAME_TIP,CARRIER_DEPTH,F6_ADJUST
from servo import f6case,f6horn,HORN_FRONT,G2M
from functools import lru_cache
from math import pi, sin,cos,tan,radians,degrees,sqrt,acos,atan
NTEETH=18;PITCH=2.512;RPD=NTEETH*PITCH/(2*pi)
PA=radians(20.);BACKLASH=.265
JAW_AT_84=52.
RACK_SHIFT=.84
# distance from the outer J5 horn plane to the RB9 frame origin
G0=rr((0,1,0),(1,0,0))@T(0,0,WRIST_TO_FRAME)
# first tooth centre at x = -3 + .911 for an 84 mm gap, right-hand rack
def phase(w):
 return -90+degrees((-3+.911+.5*PITCH+.5*(w-84))/RPD)
def tooldims():
 return dict(rackPitch=PITCH,pressureAngle=degrees(PA),teeth=NTEETH,pitchRadius=RPD,phaseClosed=phase(0),phaseOpen=phase(84),jawTravel=42.,netBacklashDesign=BACKLASH)
@lru_cache(None)
def parts102():return index(102)
@lru_cache(None)
def src(n):
 return solid(body(102,next(k for k in parts102() if k.startswith('RB9.01.062.'+n))))
def seat(id):
 j=parts102();t=inv(A(j['p004']['loc']))@A(j['p%03d'%id]['loc'])
 return t
@lru_cache(None)
def item(id):
 return go(body(102,'p%03d'%id),inv(A(parts102()['p004']['loc'])))
def at(n,id):return go(src(n),seat(id))
def cone(d0,d1,x,y,z0,z1):return cq.Solid.makeCone(d0*.5,d1*.5,z1-z0,(x,y,z0),(0,0,1))
def pinion_profile(backlash=BACKLASH):
 # Reduction of pitch thickness calculated from the measured 0.502 mm tip flat and 6.4 mm addendum line.
 rb=RPD*cos(PA);rf=6.01;ra=7.95
 rack=.502+2*(RPD-6.40)*tan(PA)
 thick=PITCH-rack-backlash
 assert thick>1.
 a0=thick/2/RPD+tan(PA)-PA
 tmax=sqrt((ra/rb)**2-1)
 def pt(r,a):return V(r*cos(a),r*sin(a),0)
 def flank(a,side):
  return [pt(rb*sqrt(1+t*t),a+side*(a0-t+atan(t))) for t in np.linspace(0,tmax,12)]
 es=[];step=2*pi/NTEETH
 for n in range(NTEETH):
  a=step*n;t1=flank(a,-1);t2=flank(a,1)
  o=pt(rf,a-a0);p=pt(rf,a+a0)
  es.extend([cq.Edge.makeLine(o,t1[0]), cq.Edge.makeSpline(t1),cq.Edge.makeThreePointArc(t1[-1],pt(ra,a),t2[-1]),cq.Edge.makeSpline(t2[::-1]),cq.Edge.makeLine(t2[0],p),cq.Edge.makeThreePointArc(p,pt(rf,a+.5*step),pt(rf,a+step-a0))])
 return cq.Wire.assembleEdges(es)
@lru_cache(None)
def pinion(lug=2.25,backlash=BACKLASH,lug_depth=1.96,blend=0.):
 # local z=0 horn face, positive towards outer teeth. print with free gear face on the bed
 gear=cq.Solid.extrudeLinear(pinion_profile(backlash),[],V(0,0,6.4)).translate((0,0,1.60))
 root=[e for e in gear.Edges() if e.geomType()=='LINE' and abs(e.Length()-6.4)<.001 and abs(np.linalg.norm(e.Center().toTuple()[:2])-6.01)<.01]
 assert len(root)==36
 gear=gear.fillet(.22,root)
 foot=cz(17.65,0,0,0,1.17).fuse(cone(17.65,12.01,0,0,1.17,2.62))
 gear=solid(foot.fuse(gear).clean())
 # button head screw in a well; 1.45 thick under head
 gear=gear.cut(cz(3.35,0,0,-.3,9)).cut(cz(6.60,0,0,1.45,9))
 for x,y in [(7,0),(-7,0),(0,7),(0,-7)]:
  lugpart=cz(lug,x,y,-(lug_depth-.26),.3).fuse(cone(lug-.42,lug,x,y,-lug_depth,-(lug_depth-.26)))
  gear=gear.fuse(lugpart)
 if blend>0.:
  roots=[e for e in gear.Edges() if e.geomType()=='CIRCLE' and abs(e.Length()-np.pi*lug)<1.e-5 and abs(e.Center().z)<1.e-5]
  assert len(roots)==4
  gear=gear.fillet(blend,roots)
 return solid(gear.clean())
@lru_cache(None)
def frame(pilot=5.80,thread=2.66):
 # restore blank at seat, then recut the spigot and thread pilot; keep datum z=-0.5
 s=src("012").copy()
 for x,y in ((10.25,8.3),(10.25,29.),(-10.25,29.)):
  s=s.cut(cz(2.34,x,y,-7.6,-4.8))
 for y in [-18,18]:
  s=s.fuse(cz(5.95,0,y,-5.65,.65))
  s=s.cut(cz(6.48,0,y,-.5,2.4))
  s=s.fuse(cz(pilot,0,y,-.62,1.54))
  s=s.cut(cz(thread,0,y,-9,1.7)).cut(cone(thread,thread+.42,0,y,1.22,1.54))
 return solid(s)  # preserve the imported split seam on the curved shaft clips
@lru_cache(None)
def washer(pilot=5.80):
 # flat underside for the kit M3 button-head screw, relieved OD to contact the inner ring only
 return solid(cz(6.92,0,0,0,.96).fuse(cz(pilot,0,0,.94,1.66)).cut(cz(3.28,0,0,-.1,1.8)).clean())
@lru_cache(None)
def carrier_plain(depth=CARRIER_DEPTH):
 # retain rear STS3215 registration, original connector opening, M2 ears and lateral ribs from RB9.075
 s=go(src("075"),rr((0,0,-1),(0,1,0),p=(0,17.30,-42)))
 s=solid(s.intersect(box(-15,15,-15,37.35,-60,-25)).clean())
 # Rebuild the sleeve with additional J5 harness clearance. Keep a screwdriver
 # path for the central screw, a recessed shoulder and a short conical lead-in.
 if depth>52.01:
  s=s.cut(box(-12.,12.,-12.,12.,-54.,-44.85))
  shaft=cone(19.80,22.80,0,0,-depth,-depth+1.5)
  shaft=shaft.fuse(cz(22.80,0,0,-depth+1.50,-45.50))
  shaft=shaft.fuse(cone(22.80,21.80,0,0,-45.50,-44.85))
  s=solid(s.fuse(shaft).clean())
  s=s.cut(cz(6.45,0,0,-depth-.1,-depth+3.)).cut(cone(6.45,4.15,0,0,-depth+3.,-depth+4.2))
  s=s.cut(cz(4.15,0,0,-depth+4.,-44.65))
 # Counterbore for four M3x6 button-head screws into J5 horn, 3.32 mm seat.
 for x in [-4.95,4.95]:
  for y in [-4.95,4.95]:
   s=s.cut(cz(3.34,x,y,-depth-.1,-38)).cut(cz(6.50,x,y,-depth+3.32,-38))
 # Two rear M2 screws share one axial service window in F40, before the wrist
 # is connected to J4. Clear the full insertion length, leaving the seats intact.
 for x in (-10.25,10.25):
  s=s.cut(cz(4.48,x,8.30,-depth-.75,-42.15))
 return solid(s.clean())
@lru_cache(None)
def jaw(d=6.2):
 # Flare the lower inner edge only. In the closed pose leave 0.89 under the head
 # of a 5.7 x 1.65 mm pan/button-head bearing screw and >=1.9 below the guide.
 t=translate_jaw(0)@seat(5)
 assert d in (6.0,6.1,6.2,6.3)
 s=src("025 Clamp (D%.1f)"%min(d,6.2)).copy()
 if d==6.3:
  s=s.cut(*[cz(d,x,0,-6.3,10.3) for x in (-16,16)])
 for y in [-18,18]:
  cutter=cz(8.0,0,y,2.6,5.60).fuse(cone(8.0,7.20,0,y,5.60,6.0))
  s=s.cut(go(cutter,inv(t)))
 # One-sided key entry. Hold the loose rack 0.84 towards the centreline.
 # After both rods pass the MF106 flanges, slide the rack outwards to catch
 # the remaining 0.60 mm shoulder, then install F64 through the rear window.
 # Offset is along +G.y for R and -G.y for L. Bearing side geometry retained.
 b=RACK_SHIFT+.22
 ramp=[[49.68,-8.55],[58.3,-8.55],[58.3,-2.+b],[56.,-2.+b],[54.,-4.+b],[49.68,-4.+b]]
 s=s.cut(go(prism(ramp,'z',-3.1,3.5),inv(seat(5))))
 return solid(s.clean())
@lru_cache(None)
def rack(extra=0.):
 # Give the outer ring 65 micrometres of nominal clearance and the flange 0.21 mm
 # above its running surface. Keep the seat and nail geometry intact.
 assert 0.<=extra<=.16
 s=src('030')
 for cut in [box(-5,44.8,-15.5,-11.48,1.69,4),box(-5,45,-15.5,-12.935+extra,-1.1,3.9)]:
  s=s.cut(go(cut,inv(seat(6))))
 return solid(s)
def translate_jaw(w):return T(.5*(w-84),0,0)
def gparts(w=40,d=6.2,lug=2.25,pilot=5.80,carrier=None,rb9=False):
 # return local part and mounting transform in G
 out={'F50':(carrier if carrier is not None else carrier_plain(),T(0,0,0. if rb9 else F6_ADJUST)),
      'F60':(frame(pilot),np.eye(4)),
      'F61':(pinion(lug),T(0,0,-3.8 if rb9 else HORN_FRONT)@R("z",phase(w)))}
 for side,rot in [('R',np.eye(4)),('L',R('z',180))]:
  p=rot@translate_jaw(w)
  out['F62'+side]=jaw(d),p@seat(5)
  out['F63'+side]=rack(),p@seat(6)
  out['F64'+side]=src('100'),p@seat(44)
  out['F65'+side]=washer(pilot),rot@T(0,-18,3.46)@R('x',180)
 return out
def hardware(w,rb9=False):
 # only components of the arm already present in the kit plus the user's four guide components
 o={'rail1':item(10),'rail2':item(23),'bearing1':item(22),'bearing2':item(26)}
 adj=0. if rb9 else F6_ADJUST
 depth=CARRIER_DEPTH-adj
 if rb9:
  for i in [11,12,13,14,16,17,18]:o['F6servo%d'%i]=item(i)
  o['F6horn']=go(item(15),R("z",phase(w)))
 else:
  o['F6servo13']=f6case()
  # Three insulated strands of the reference lead, exiting at G.z = -45.0.
  plug=go(item(18),T(0.,0.,-.40)).intersect(box(-1,11,10,18,-46.,-42.30))
  o['F6servo18']=cq.Compound.makeCompound([solid(i) for i in plug.Solids()])
  o['F6horn']=f6horn(phase(w))
 o['F6screw']=item(19).translate((0,0,1.45+(0 if rb9 else HORN_FRONT+3.8)))
 o['F5horn']=go(item(98),T(0,0,52-depth)@R('z',45))
 o['F5screw']=item(103).translate((0,0,52-depth))
 for x in [-4.95,4.95]:
  for y in [-4.95,4.95]:
   o['F5bolt%s,%s'%(x,y)]=item(19).translate((x,y,-depth+3.32+3.8))
 for y in [-18,18]:
  o['bearing_bolt%s'%y]=item(19).translate((0,y,3.46+3.8))
 for i in [41,42,46,47,48,49,50]:
  o['F6casebolt%d'%i]=go(item(i),T(0.,.05 if i in [41,48] and not rb9 else 0.,adj if i in [41,46,47,48] else 0.))
 return o
if __name__=='__main__':
 print(tooldims())
 for k,(s,m) in gparts().items():
  print(k,summary(go(s,m)),s.isValid(),flush=True)
