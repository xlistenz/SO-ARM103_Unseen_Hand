"""Reference centreline models. Each flexible span has a true connector point or one end
of an installed channel for its endpoint. Movable wires never run down a motor bore.
Flex tail length is measured between ends of plugs; guide lengths are included explicitly.
"""
from cable import *
from dataclasses import field as dcfield
BEND=6.65;BUS=1.60;CAM=2.0
CAMBEND=14.5
def around(x,r,theta):
 return np.array([x,-.178+r*np.cos(np.deg2rad(theta)),236.77+r*np.sin(np.deg2rad(theta))])
def pathspec(h,key,bias=0):
 j=int(key[1]) if key[0]=='C' else int(key[0])
 m=h.map
 a=h.port
 g=h.guide
 def slot(k):return g(k,-1 if k[0] in '23' else 1)
 def s(c,t,points,n,length,R=BEND,r=BUS):return arc(c,t,points,R,r,n),length
 def loop(k1,k2,points,n,length,R=CAMBEND):
  return s(slot(k1)[1],slot(k2)[0],points,n,length,R,CAM)
 if key=='01a':
  return s(a(0),g('03')[0],[[-109.,14.,59.],[-115.,8.,43.],[-108.,0.,22.]],8,77.6)
 if key=='01b':
  return s(g('03')[1],reverse(a(1,-1)),[[-43.,0.,20.5],[-29.,-4.,13.8],[-19.,-5.,16.]],7,57.)
 if key=='12a':
  return s(a(1),g('04')[0],[[-14.6,10.,16.6],[-14.8,17.,17.6],[-15.4,24.,23.]],6,39.8)
 if key=='12b':
  b=g('04')[1]
  return s(b,reverse(a(2)),[b[0]+12*b[1],[-5.,45.,70.],m(1,[14.,45.,85.]),m(1,[25.,36.,104.])],11,94.8)
 if key=='23a':
  p=a(2,-1);t=slot('23')[0]
  return s(p,t,[p[0]+18*p[1],m(2,[30.4,43.,125.]),t[0]-7*t[1]],6,48.76)
 if key=='23b':
  p=slot('22')[1];t=reverse(a(3,-1))
  return s(p,t,[m(2,[31.4,36.,216.]),m(2,[43.4,33.,227.])],5,35.)
 if key=='34a':
  p=a(3);t=slot('33')[0]
  return s(p,t,[p[0]+14*p[1],m(3,[67.,39.,233.]),t[0]-7*t[1]],6,39.76)
 if key=='34b':
  p=slot('32')[1];t=reverse(a(4,-1))
  return s(p,t,[m(3,[158.,34.,231.]),m(3,[171.2,32.5,230.6])],5,44.)
 if key=='45a':
  p=a(4);t=g('42')[0]
  return s(p,t,[p[0]+20*p[1],m(4,[213.,42.,229.]),m(4,[243.,40.,216.]),m(4,[248.,26.,212.]),t[0]-6*t[1]],12,97.2,6.65)
 if key=='45b':
  return s(g('42')[1],reverse(a(5)),[m(4,v) for v in [[214.,15.,215.],[208.,14.,220.],[208.,13.8,229.]]],6,37.4,6.60)
 if key=='56a':
  return s(a(5,-1),g('43')[0],[m(4,v) for v in [[208.,13.8,243.],[207.,14.,253.],[214.,15.,258.]]],6,31.4 if h.arm=='F' else 28.9,6.75)
 if key=='56b':
  p=g('43')[1]
  if h.arm=='F':
   e=reverse(a(6))
   # Leave the centre of the gripper clear. Loop away from the screw-on pinion.
   lam=70.5-h.q[4]+2.789
   out=55+32*bias
   z=[around(251.,35.,55.),around(269.,43.,out),around(257.,48.,(out+lam)/2),around(257.,34.,lam),around(260.,21.,lam),around(263.,16.,lam)]
   return s(p,e,[m(4,i) for i in z],14,100.5,6.65)
  e=reverse(a(6,-1))
  lam=164.4-h.q[4]+2.789+360*bias
  z=[around(252.,31.,68.),around(258.,38.,(56+lam)/2),around(266.,40.,lam),around(272.,31.,lam)]
  return s(p,e,[m(4,i) for i in z],13,105.7,6.65)
 if key=='C12':
  return loop('05','13',[[-21.,-32.,59.5],[0.,-58.,49.],m(1,[26.,-53.,46.]),m(1,[30.,-31.,62.])],12,117.+8.5*(1.-np.cos(np.deg2rad(h.q[1]))))
 if key=='C23':
  aa,bb=slot("13")[1],slot("25")[0]
  return loop('13','25',[aa[0]+aa[1]*10.,m(1,[30.3,-35.,119.]),bb[0]-bb[1]*9.],5,43.60-8.5*(1.-np.cos(np.deg2rad(h.q[1]))))
 if key=='C34':
  return loop('24','35',[m(2,[30.,-36.,218.]),m(2,[32.,-51.,230.]),m(3,[58.,-49.,232.]),m(3,[64.,-34.,231.6])],9,68.)
 if key=='C45':
  return loop('34','41',[m(3,[160.,-34.,231.6]),m(3,[178.,-52.,239.]),m(4,[195.,-48.,236.8]),m(4,[199.,-32.,236.8])],10,81.)
 if key=='C56':
  p=g('41')[1];t=g('52')[0]
  angle=-h.q[4]+2.789
  z=[around(237.,37.,185.),around(247.,43.,188.+angle/2),around(261.,36.,214.+angle),around(275.,24.,210.+angle)]
  return loop('41','52',[m(4,d) for d in z]+[t[0]-14*t[1]],11,98.)
 raise KeyError(key)
FLEX={
 '01a':0,'01b':0,'12a':0,'12b':1,'23a':2,'23b':0,'34a':3,'34b':0,
 '45a':4,'45b':4,'56a':4,'56b':5,'C12':1,'C23':2,'C34':3,'C45':4,'C56':5}
JOINTS={1:(-70,70),2:(-82,78),3:(-77,80),4:(-83,84),5:(-80,85)}
def test_one(h,key,fixed=True,bias=0,verbose=False,iters=350,spacing=False):
 cur,L=pathspec(h,key,bias)
 x,v,p=cur.optimize(h.ff,L if fixed else None,maxiter=iters,clear=.60,factor=.75)
 if v['R']<cur.R-.08 or v['clear']<.38 or (fixed and abs(v['L']-L)>.22):
  x,v,p=cur.optimize(h.ff,L if fixed else None,warm=x,maxiter=iters,clear=.54,factor=1.75)
 # non-consecutive self approach
 q=uniform_sample(p,max(15,int(length(p)/.65)))
 pairs=cKDTree(q).query_pairs(2*cur.r+.48,output_type='ndarray')
 close=np.diff(pairs,axis=1).max(initial=0)>12
 v['self']=bool(close)
 if verbose:
  print(key,'nom',L,round(v['L'],2),np.round([v['R'],v['clear'],v['E']],2),v['n'],v['self'],'near',v['contact'].round(1),'bend',v['tight'].round(1))
  print(np.round(uniform_sample(p,9),1).tolist())
 return x,v,p
def explore(arm,keys,fixed=True):
 for key in keys:
  j=FLEX[key];ys=[*JOINTS[j],-45.,0.,45.] if j else [0.]
  out=[]
  for y in sorted(set(ys)):
   q=ZERO.copy()
   if j:q[j-1]=y
   h=Harness(arm,q)
   x,v,p=test_one(h,key,fixed)
   out.append('%.1f/%.1f/%.1f%s'%(v['L'],v['R'],v['clear'],'*' if v['self'] else ''))
  print(arm,key,*out,flush=True)
if __name__=='__main__':
 if len(sys.argv)>1:explore(sys.argv[1],sys.argv[3:] or list(FLEX),int(sys.argv[2]))
 else:
  explore("F",FLEX)
  explore("L",['56b'])
