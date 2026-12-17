"""Bill of installed screws. All coordinates are in mm. +z is the withdrawal
direction, z=0 is the underside of the head. Threads are contact interfaces.
The two reference envelopes are d5.70 x 1.65 and d3.80 x 2.00 from RB9.
"""
from casefix import screw,seats
from horns import SEATS,ctrs
from rig import *
from packet import read as packet
from collections import Counter
import csv
@dataclass
class Bolt:
 id:str
 target:str
 node:int
 mat:np.ndarray
 kind:str
 group:str
 existing:str=''
 @property
 def dia(self):return 3. if self.kind=='M3' else 2.
 @property
 def head(self):return 5.7 if self.dia==3. else 3.80
 @property
 def thickness(self):return 1.65 if self.dia==3. else 2.
 def placed(self):return Part(self.id,self.kind,self.node,self.mat,bolt(self.kind),'screw')
@lru_cache(None)
def bolt(kind):
 if kind=='M3':return solid(go(item(19),T(0,0,3.8)))
 return solid(go(item(42),T(10.25,-29.,5.)))
def bolts(a,data=None):
 if data is None:data=packet(a)
 leader=a=='L'
 ms=[]
 for p in ['base','basecap','shoulder','j2cap','upper','fore','j4cap','wrist']+(['roll','handle'] if leader else []):
  k=a+PRINTED[p];d=data[k]
  for q in seats(p):
   ms.append(Bolt(k+q.name,k,d['node'],d['tr']@q.mat,'PA2','case' if p not in ['basecap','handle'] else 'joint'))
 tr=data[a+'02']['tr']
 for i,(x,y) in enumerate([(x,y) for x in [6.3667,22.8667] for y in [10.50,-10.50]]):
  ms.append(Bolt(a+'02P'+str(i+1),a+'02',0,tr@T(x,y,-5.)@R('x',180),'PA2','pcb'))
 for p in ['shoulder','upper','fore','wrist','roll']+(['trigger'] if leader else []):
  j,end,h,r,dep=SEATS[p]
  k=a+PRINTED[p]
  ms.append(Bolt(a+'J%dZ'%j,a+'M%d'%j,j,R('x',180),'M3','centre'))
  if j==5 and not leader:continue
  for i,(x,y) in enumerate(ctrs(p)):
   ms.append(Bolt(k+'H'+str(i+1),k,j,T(x,y,-h)@R('x',180),'M3','drive'))
   if r is not None:ms.append(Bolt(k+'I'+str(i+1),k,j,T(x,y,end+r),'M3','idler'))
 if not leader:
  # Existing RB9 bolts in G are included only once. Their centre lines are
  # reconstructed analytically so a small chamfer does not move a datum.
  for x in [-4.95,4.95]:
   for y in [-4.95,4.95]:
    b='F5bolt%s,%s'%(x,y)
    ms.append(Bolt(b,'F50',5,G0@T(x,y,-WRIST_TO_FRAME+3.32),'M3','drive',b))
  for i,x,y in [(41,10.25,32.75),(48,-10.25,32.75),(46,10.25,8.30),(47,-10.25,8.30)]:
   b='F6casebolt%d'%i
   ms.append(Bolt(b,'F50',5,G0@T(x,y+(.05 if i in [41,48] else 0.),-40.20+F6_ADJUST)@R('x',180),'PA2','case',b))
  for i,x,y in [(42,-10.25,29.),(49,10.25,29.),(50,10.25,8.30)]:
   b='F6casebolt%d'%i
   ms.append(Bolt(b,'F60',5,G0@T(x,y,-5.),'PA2','case',b))
  for y in [-18,18]:
   b='bearing_bolt%s'%y
   ms.append(Bolt(b,'F65'+('R' if y<0 else 'L'),5,G0@T(0,y,3.46),'M3','bearing',b))
  ms.append(Bolt('F6screw','F61',5,G0@T(0,0,HORN_FRONT+1.45),'M3','pinion','F6screw'))
  for t in ms:
   if t.existing:
    boxm=data[t.id]['mesh'].copy().apply_transform(inv(t.mat)@data[t.id]['tr']).bounds
    assert np.allclose(boxm,[[-t.head/2,-t.head/2,-6],[t.head/2,t.head/2,t.thickness]],atol=.02),(t.id,boxm)
 assert len(set(t.id for t in ms))==len(ms)
 assert Counter(t.kind for t in ms)==dict(M3=46 if leader else 44,PA2=29 if leader else 31)
 return ms
def write():
 with open(D2/'screws.csv','w',newline='',encoding='utf-8-sig') as f:
  w=csv.writer(f)
  w.writerow(['arm','id','type','length_mm','through','application','node','head_d_mm','head_h_mm','seat_X','seat_Y','seat_Z','axis_X','axis_Y','axis_Z'])
  for arm in ['L','F']:
   registry=bolts(arm)
   print(arm,Counter((b.kind,b.group) for b in registry))
   for b in registry:w.writerow([arm,b.id,b.kind,6,b.target,b.group,b.node,b.head,b.thickness,*b.mat[:3,3].round(5),*b.mat[:3,2].round(6)])
if __name__=='__main__':write()
