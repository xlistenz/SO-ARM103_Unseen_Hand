"""Manual tool-envelope access before cables and drive train are installed.
A diameter is the complete outside shaft (not the across-flats dimension).
"""
from rangecheck import *
from studio import save_json
D2=Path('02_mechanism')
def shaft(x,y,z0,z1,dia=3.50):
 m=fcl.Cylinder(dia/2.,abs(z0-z1))
 return fcl.CollisionObject(m,ft(T(x,y,(z0+z1)*.5)))
def withdraw(x,y,zrear,sign,d=.0):
 # Driver starts 0.12 away from the seating face.
 return shaft(x,y,zrear+.12*sign,zrear+78.*sign,d)
def wrist_arm(tool=3.4,quick=False):
 arm='F';data=read(arm);m=linkmeshes(data)
 carrier={k:Item(m[k].copy().apply_transform(inv(GR0))) for k in ['F50','F60','F6servo13','F6servo18','F52','F61']}
 stage0=Item(compound(m[k] for k in ['FM5']))
 stage1=Item(compound(m[k] for k in ['F40','FM5']))
 stage2=Item(compound(m[k] for k in ['F40','FM5','F41','F42','F43']))
 vals={}
 # Driver for the four bolts on J5. The F6 case must not yet be installed.
 for k,v in data.items():
  if 'bolt' not in k or k.startswith('bearing'):continue
  b=v['mesh'].bounds
  x,y=b.mean(axis=0)[:2]
  first='F5bolt' in k
  front=b[0,2]>-12.
  sign=1 if first or front else -1
  depth=(b[1,2] if sign==1 else b[0,2])
  o=withdraw(x,y,depth,sign,tool)
  head=withdraw(x,y,depth,sign,5.82 if first else 3.89)
  if first:head=shaft(x,y,depth-1.54,-32,5.82)
  fixed=['F50'] if first or not front else ['F60']
  stat={j:gap(o,carrier[j].o) for j in fixed}
  heads={j:gap(head,carrier[j].o) for j in fixed}
  entry=dict(pos=[x,y,depth],direction=sign,diameter=tool,static=stat,head= heads)
  if sign==-1:
   for key,grp in [('bare',stage0),('mount',stage1),('caps',stage2)]:
    # Transform J4 model into the rolling F50 coordinate system.
    ag=np.arange(-157.,162.9,2. if quick else 1.)
    ds=[];hc=[]
    for q in ag:
     grp.update(inv(J[5]@R('z',q)@GR0))
     a=gap(o,grp.o);ds.append(a)
     hc.append(gap(head,grp.o) if a>.1 else 0.)
    i=np.argmax(ds)
    ok=ag[(A(ds)>.2)&(A(hc)>.08)]
    entry[key]=dict(max=ds[i],angle=ag[i],ok=intervals(ok,ag[1]-ag[0]))
   print(k,stat,heads,'max',[round(entry[q]['max'],2) for q in ['bare','mount','caps']],'angles',entry['bare']['ok'],entry['mount']['ok'],flush=True)
  else:print(k,stat,heads,flush=True)
  vals[k]=entry
 save_json(D2/('driver_clearance_%.1f.json'%tool),vals)
 return vals
if __name__=='__main__':
 wrist_arm(float(sys.argv[1]) if len(sys.argv)>1 else 3.4,len(sys.argv)>2)
