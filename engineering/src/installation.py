"""Mechanical reference layer, generated in the same assembly frame as the printing packet.
Actuators are split into housing, drive plate and idler. The PCB is a dimensional proxy.
Machine identifications in the sales BOM do not establish the shape of every small connector.
"""
from fixings import *
from servo import housing,horn
from dataclasses import asdict
from packet import read as load_packet
from functools import lru_cache
@lru_cache(None)
def routed_board():
 # Frame of xx02. Measured mounting-hole pitch from SO101 Seeed plate.
 s=box(-17.1333,24.8667,-12.5,12.5,-5.,-3.4)
 ledges=[e for e in s.Edges() if abs(e.Length()-1.6)<.001]
 s=s.fillet(.88,ledges)
 for x in [6.3667,22.8667]:
  for y in [-10.5,10.5]:s=s.cut(cz(2.50,x,y,-6,-3.2))
 out={'board':solid(s)}
 out['socket']=box(9.30,19.90,6.97,12.08,-11.6,-5.)
 out['socket3']=box(9.56,19.64,7.30,11.70,-17.33,-11.6)
 out['USB']=box(-17.88,-10.,-4.45,4.45,-8.40,-5.).cut(box(-18,-14.,-3.75,3.75,-8.,-5.39))
 out['jack']=box(11.,20.,-10.,-2.15,-14.,-5.)
 for i,x in enumerate([13.75,17.25]):
  out['jack']=out['jack'].cut(cz(2.65,x,-6.10,-15.,-12.85))
  out[f'jackS{i+1}']=cz(2.45,x,-6.10,-13.92,-12.85).cut(box(x-2,x+2,-6.37,-5.83,-14.,-13.53))
 out['cap']=cz(6.5,20.,1.75,-12.5,-5.)
 out['coil']=box(8.,13.,-.4,4.6,-9.6,-5.)
 out['driver']=box(-7.75,-2.,-2.67,2.2,-6.95,-5.)
 for i,y in enumerate([-8.89,8.89]):
  pin=box(-16.46,1.38,y-1.32,y+1.32,-13.6,-5.)
  tails=[]
  for k in range(7):
   x=-15.16+2.54*k
   pin=pin.cut(cz(1.26,x,y,-14.,-9.9))
   tails.append(cz(.95,x,y,-3.4,-1.2))
  out['P'+str(i)]=pin
  out['tails'+str(i)]=cq.Compound.makeCompound(tails)
 return out
def pcb(arm,data):
 i=arm+'02'
 return {arm+'PCB_'+k:Part(arm+'PCB_'+k,k,0,data[i]['tr'],s,'PCB') for k,s in routed_board().items()}
def split_servos(arm):
 names=['shoulder','upper','fore','wrist','roll']+(['trigger'] if arm=='L' else [])
 parts={}
 for p in names:
  j,z,_,_,_=SEATS[p];n=arm+'M'+str(j)
  parts[n]=Part(n,n,j-1,VM[j],housing(),'motor')
  t=0. if p!='trigger' else np.degrees(np.arctan2(6.9195,1.0588))-45.
  parts[n+'H']=Part(n+'H','drive',j,R('z',t)@R('x',180.),horn(),'drive')
  if z is not None:parts[n+'I']=Part(n+'I','idler',j,T(0,0,z),horn(False),'idler')
 return parts
def additions(arm,data=None,hardware=True):
 if data is None:data=load_packet(arm)
 x=split_servos(arm)
 x.update(pcb(arm,data))
 if hardware:x.update({b.id:b.placed() for b in bolts(arm,data) if not b.existing})
 return x
def append(arm,data,full=True):
 # Update the commissioning mesh without modifying the stored printing packet
 new=additions(arm,data,hardware=full);cache={}
 for k,p in new.items():
  key=id(p.shape)
  if key not in cache:
   m=p.mesh();assert m.is_volume,k
   cache[key]=m
  data[k]=dict(label=p.label,node=p.node,tr=p.transform,group=p.group,mesh=cache[key])
 return data
def preview(arm):
 from packet import cachepath
 loc=cachepath(arm,'kit');loc.mkdir(parents=True,exist_ok=True)
 d=load_packet(arm);e=append(arm,d)
 out={}
 for k,v in e.items():
  if v['group'] not in ('motor','PCB','drive','idler','screw'):continue
  m=v['mesh'];out[k]={i:u for i,u in v.items() if i!='mesh'}
  np.savez(loc/(k+'.npz'),V=m.vertices,F=m.faces)
 print(arm,len(out),'additional references',flush=True)
 dumpjs(loc/'manifest.json',out)
if __name__=='__main__':
 for a in sys.argv[1:] or ['F','L']:preview(a)
 write()
