"""Rendered product views of the actual v02 part and fixture meshes.
Angles describe presentation, not operational setpoints."""
from photo import *
def posed(tag):
 i=int(tag[3:])
 sweep,ql,qf,w,h= [
   (26,[-24,17,43,-12,55],[-24,17,43,52,55],55,132),
   (38,[-9,-5,62,-30,46],[-9,-5,62,77,46],44,140),
   (22,[-12,12,46,-4,63],[-12,12,46,54,63],62,119),
   (-29,[-18,8,55,-17,55],[-18,8,55,-57,55],55,112),
   (-36,[-4,7,32,-16,48],[-4,7,32,-62,48],47,99),
   (28,[-4,-10,38,15,36],[-4,-10,38,56,36],35,160),
   (22,[-17,18,30,2.789,41.475],[-17,18,30,47,41.475],40,116),
   ((20,-27),[-17,11,41,-18,48],[-17,11,41,-59,48],47,125),
   (-27,[-13,5,40,38,57],[-13,5,40,-53,57],57,128),
   ((-27,-33),[-23,12,54,39,54],[-23,12,54,-40,54],54,113),
   ((-24,-31),[-27,18,38,30,46],[-27,18,38,-60,46],46,114)
 ][i]
 n=0 if i<4 else 10
 def posed_arm(a,q):
  hand=1 if a=='L' else -1
  return arm(a,[0,*q],w,base=T(-hand*(h+203),hand*n,0)@R('z', (0 if a=='L' else 180)+hand*(sweep[int(a=='F')] if isinstance(sweep,tuple) else sweep)),cam=False)
 v={**posed_arm('L',ql),**posed_arm('F',qf)}
 return v,dict(eye=(.0,-1.,.31 if i<4 else .28 if i>=7 else .43),size=(2470,1032),bleed=1.091,ground=True)
def show_piece(tag):
 key=tag[:1];i=tag[-1]
 q=SHOW.copy()
 q[-2]=6
 if key=='G':
  q[-1]=55.
  p=arm('L',q,leads=False,choose=lambda k,v:v['node']>=5)
  return p,dict(eye=[(.27,-1,.21),(-.22,1.,.45),(-.83,-1.,-.05),(.62,-.84,.53)][int(i)],size=(1230,1270),bleed=1.12)
 if key=='J':
  p=tool(w=(50.,47.,46.,50.)[int(i)])
  return p,dict(eye=[(.45,1.45,.71),(-.97,.89,.62),(-.42,-1.31,.38),(.48,1.16,-.55)][int(i)],up=(0,0,-1),size=(1540,1140),bleed=1.14)
 if key in 'FL':
  q[1:4]=[-21,9,48]
  q[-2]=[47.,-51.,68.,6.][int(i)] if key=='F' else [-5.,22.,-17.,-24.][int(i)]
  return arm(key,q,54,cam=False),dict(eye=[(.55,-1.,.35),(.44,1.,.23),(-.46,-1.,.32),(-.35,1.,.41)][int(i)],size=(1650,1270),ground=True,bleed=1.14)
 raise KeyError(tag)
def savepic(tag,size,spp):
 p,opts=posed(tag) if tag.startswith('duo') else show_piece(tag)
 opts['size']=[round(i*size) for i in opts['size']]
 path=OUT if size>=1. else SCR
 ray(p,path/(tag+'.png'),spp=spp,**opts)
if __name__=='__main__':
 for key in sys.argv[3:]:savepic(key,float(sys.argv[1]),int(sys.argv[2]))
