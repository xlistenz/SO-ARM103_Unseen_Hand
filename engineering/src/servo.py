"""SO101 motor based on the same STS3215_03a dimensions as its URDF.
The single-piece STEP is split at the mounting faces. Output plate holes are pilot
diameters. Rotation of the two plates follows the driven link. No spline detail.
"""
from geom import *
from frames import F6_ADJUST
from functools import lru_cache
# The data of the SO-102 tool is 32.00 across the PA2 mounting faces. The SO101
# reference has 31.80; F50 and F60 attach independently to opposite faces.
ORIGINAL_BACK=-39.
F6_TRANSLATION=22.90
HORN_FRONT=18.70-F6_TRANSLATION
G2M=rr((0,1,0),(-1,0,0),p=(12.5,0,F6_TRANSLATION))
@lru_cache(None)
def housing():
 s=body(101,'STS3215_03a')
 # Remove only the plates of the fused motor model and the integral screw head.
 a=cz(20.016,12.5,0.,16.20,21.4)
 b=cz(20.016,12.5,0.,-19.,-15.60).cut(cz(6.,12.50,0.,-19.5,-15.41))
 c=cz(2.5,12.50,0.,12.,17.)
 return solid(s.cut(a,b,c).clean())
@lru_cache(None)
def horn(power=True,lugs=False):
 # local +Z outward. Outer surface = 0.
 h=2.50 if power else 2.10
 s=cz(20.,0,0,-h,0.).cut(cz(3.15 if power else 6.04,0,0,-3,.5))
 for theta in (np.arange(4)*90.+(0 if lugs else 45)):
  x,y=7.*np.array([np.cos(np.deg2rad(theta)),np.sin(np.deg2rad(theta))])
  s=s.cut(cz(2.50,x,y,-3.,1.))
 return solid(s.clean())
def f6case():return go(housing(),inv(G2M))
def f6horn(phase):return go(horn(True,True),T(0,0,HORN_FRONT)@R('z',phase))
if __name__=='__main__':
 from gripper import frame,carrier_plain,pinion,phase,item,rack,seat
 for v in [housing(),horn(),horn(False),horn(True,True)]:
  print(pp(v),v.isValid(),mesh(v).is_volume,flush=True)
 h=f6case()
 b=carrier_plain().translate((0,0,F6_ADJUST))
 f=frame()
 for w in [0.,42.,84.]:
  g=go(pinion(),T(0,0,HORN_FRONT)@R('z',phase(w)))
  r=go(rack(),T(.5*(w-84),0,0)@seat(6))
  p=f6horn(phase(w))
  test=[(h,b),(h,f)] if w==0. else []
  for i,(a,z) in enumerate([(p,f),(p,g),(g,f),(g,r),(p,h)]+test):
   ov=sum(s.Volume() for s in a.intersect(z).Solids())
   print(w,i,round(ov,4),round(z.distance(a),4),flush=True)
