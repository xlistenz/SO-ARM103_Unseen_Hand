"""Mounting-face compatibility with STS3215_03a (mm).
Preserve the drive-face datum, add running clearance to side tapers, connector shoulders
and rear locating pin. Separate axis for the L50 driver from the screw seat.
"""
from casefix import *
from functools import lru_cache
def relief(p,s):
 tools=[];plugs=[]
 def add(v):tools.append(go(v,offset(p)))
 def joint(v):tools.append(go(v,inv(pinfo(p)[2])))
 if p in ('base','roll'):
  # The barrel tapers reach 12.40 from the motor centre plane.
  for sign in [-1,1]:
   add(box(-22.80,-12.12,*sorted([sign*12.06,sign*12.63]),-14.85,14.85))
 if p in ('j2cap','j4cap'):
  # Keep both ear lands at the mounting datum. The rear connector shroud is wider.
  add(box(-22.81,-4.13,8.34,12.62,-15.90,-14.95))
  add(box(-17.65,-5.31,5.94,9.46,-17.97,-15.42))
  # A short annulus closes the source's 0.1-0.2 gap on the powered face.
  seat=cz(4.08,-16.5,10.25,15.9,16.36).cut(cz(2.50,-16.5,10.25,15.8,16.7))
  plugs.append(go(seat,offset(p)))
 if p=='wrist':
  add(box(-17.65,-5.31,-9.46,9.46,-20.,-15.55))
  add(cz(6.56,12.5,0.,-18.75,-15.45))
  # The end of a legacy boss approaches the manual grip plane at J5.
  tools.append(box(-36.,40.,-26.,26.,-39.,-37.36))
 if p=='shoulder':
  joint(cz(6.79,0.,0.,35.85,37.45))
  # The stock J1 entry is exactly 6 mm on one side of the rear axle.
  # Continue the rear recess to the edge without disturbing the two screw pairs.
  joint(box(0.,17.,-3.18,3.18,36.03,37.45))
 if p in ('shoulder','wrist','roll'):
  # Circular relief for the 20.0 drive plate. Do not cut the flat surface z=0.
  joint(cz(20.52,0.,0.,0.,2.70))
 if p=='roll':
  # Reach J5 before adding the L6 case and before sliding on the grip.
  for i in [1,-1]:joint(cz(4.07,-4.94975,i*4.94975,-43.,-33.85))
 if p=='handle':
  # local relief at start of the female slide, outside the working taper
  tools.append(box(-34.35,-28.49,-11.20,11.20,36.55,37.26))
 w=s.copy()
 if plugs:w=w.fuse(*plugs)
 if tools:w=w.cut(*tools)
 try:return solid(w.clean())
 except AssertionError:return solid(w)
def trial(p,arm):
 from guides import altered,handle
 from horns import drill
 if p in ('base','wrist','j2cap','basecap'):s=altered(arm,PRINTED[p])
 elif p=='handle':s=handle()
 else:s=stock(p)
 if p in ('shoulder','wrist','roll','upper','fore'):s=drill(p,s)
 a=apply(p,s)
 b=relief(p,a)
 print(arm,p,'cut',round(a.Volume()-b.Volume(),2),selftest(p,b),flush=True)
 return b
def test():
 from servo import housing,horn
 import traceback
 from links import getlink
 from horns import tools_fit
 data={}
 for p in ['base','shoulder','j2cap','j4cap','wrist','roll','handle']:
  try:
   s=trial(p,'F' if p!='roll' else 'L');data[p]=s
   if p!='handle':
    c=s.intersect(go(housing(),offset(p)))
    print('case',p,[(round(k.Volume(),4),bounds(go(k,inv(offset(p)))).round(3).tolist()) for k in c.Solids() if k.Volume()>.0001],flush=True)
   if p in ('shoulder','wrist','roll'):
    print('tools',tools_fit(p,s),flush=True)
    c=go(s,pinfo(p)[2]).intersect(go(horn(),R('x',180)))
    print('horn',sum(k.Volume() for k in c.Solids()),flush=True)
  except Exception:traceback.print_exc()
 data['fore']=getlink('fore','F','V')
 for p,k in [('shoulder','j2cap'),('fore','j4cap'),('roll','handle')]:
  if p in data and k in data:
   u,v=(go(data[q],pinfo(q)[2]) for q in (p,k))
   print('pair',p,k,sum(i.Volume() for i in u.intersect(v).Solids()),flush=True)
if __name__=='__main__':test()
