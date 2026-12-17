"""Assemble distal rigid-body loads and differential deflections for both printed links.
Includes self weight from sliced sections. Cases displayed as overloads are virtual, not commands.
"""
from fea import *
from dyn import *
import itertools
D3=Path('03_analysis')
def cases(arm):
 q,a=solve_plane(175,15,90)
 qs=[0.,76.03204,-73.82455,-2.20749,2.789,0.]
 pick=q.tolist()+[0.]
 flex=[-50.,-16.,25.,54.,-24.,0.]
 if arm=='F':
  return {
   'straight_100':(qs,100,None,None,None,None),
   'pickup_100':(pick,100,None,None,None,None),
   'low_100':(flex,100,None,None,None,None),
   'offset_100':(pick,100,[0.,40.,0.],None,None,None),
   'side_stop_100':(pick,100,None,[0.,1.5,0.],None,None),
   'roll_disturbance':(pick,100,None,None,None,[0.,0.,150.]),
  }
 qs[5]=38.;pick[5]=35.;flex[5]=42.
 return {
  'teach_down':(qs,0,None,None,[0.,0.,-8.],None),
  'teach_side':(qs,0,None,None,[0.,4.,0.],None),
  'raise':(pick,0,None,None,[0.,0.,6.],None),
  'trigger':(flex,0,None,None,[-5.,0.,0.],[0,130.,0]),
  'roll_disturbance':(qs,0,None,None,None,[220.,0.,0.]),
  'side_stop':(flex,0,None,[0.,1.5,.5],None,None)}
def frame(p):
 return T(-65.085,12.,18.2)@R('x',180) if p=='upper' else T(-64.8499,-32.,18.2)@R('x',180)
def loads(arm,p,mass,info,scenario):
 q,payload,ecc,acc,ext,tor=scenario
 ns=fk(q);h=2 if p=='upper' else 3
 ref=ns[h]@frame(p);r=ref[:3,:3]
 port=pts(ref,info['constraints']['port'])
 tip=pts(ns[5],TCP if arm=='F' else [-56.,0.,-67.])
 g=np.array([0.,0.,-G])
 if acc is not None:g-=acc
 total=np.zeros(3);moment=total.copy()
 def add(F,pos):
  nonlocal total,moment
  total+=F;moment+=np.cross(pos-port,F)
 for row in mass:
  if row['node']<h or row['id']==arm+str(10*h):continue
  add(g*(row['g']*.001),pts(ns[row['node']],row['com']))
 if payload:
  add(g*(payload*.001),tip+(A(ecc) if ecc is not None else 0.))
 if ext is not None:add(A(ext),tip)
 if tor is not None:moment+=tor
 Q=np.r_[r.T@total,r.T@moment,r.T@g/G]
 C=A(info['C'])
 v=C@Q
 delta=r@v[:3]+np.cross(r@v[3:],tip-port)
 return dict(load=Q,port=v,tip=tip,delta=delta,angles=v[3:])
def anchor(arm):
 return text_json(D3/('anchor_'+arm+'.json'))
def bench_data():
 weights={}
 for tag in ['bench','bench2','bench3','bench4','bench5','bench6','bench7','bench8','bench9']:
  fn=TMP/tag/'weights.json'
  if fn.exists():weights.update(text_json(fn)['parts'])
 return weights
def rows(arm,key1,key2,base,weights):
 o=[]
 for r in base:
  s=r.copy();k=r['id']
  if k in (arm+'20',arm+'30'):
   i=weights[k+'_'+(key1 if k[1]=='2' else key2)]
   tf=frame('upper' if k[1]=='2' else 'fore')
   s.update(g=i['g'],com=pts(tf,i['com']),inertia=tf[:3,:3]@A(i['inertia'])@tf[:3,:3].T)
  o.append(s)
 return o
def evaluate(arm,a,b,ma,weights,size,tag='',cs=None):
 parts=['upper','fore'];keys=[arm+'_'+p+'_'+k for p,k in zip(parts,[a,b])]
 info=[text_json(FOLD/(k+'_'+str(float(size))+tag+'.json')) for k in keys]
 case=cases(arm) if cs is None else cs
 data=rows(arm,a,b,ma,weights)
 m=sum(q['mass_g'] for q in info)
 result={}
 for c,t in case.items():
  res=[loads(arm,p,data,k,t) for p,k in zip(parts,info)]
  v=sum(j['delta'] for j in res)
  result[c]=dict(mm=np.linalg.norm(v),vector=v,links=res)
 gcases=grouped(data,100 if arm=='F' else 0)
 fast=np.array(next(iter(case.values()))[0])
 torque=gravity(batch(fast),gcases)[0]
 return dict(parts=keys,grams=m,cases=result,static=torque,peak=max(t['mm'] for t in result.values()),angle=fast)
def compare(arm,keys='BCDEGHIJ',size=3.,tag='',ma=None,verbose=True):
 weights=bench_data()
 ma=anchor(arm) if ma is None else ma
 out={}
 for a,b in itertools.product(keys,repeat=2):
  try:r=evaluate(arm,a,b,ma,weights,size,tag)
  except (FileNotFoundError,KeyError):continue
  if not out:bref=r
  r['mass_change']=r['grams']/bref['grams']-1
  r['worst_change']=r['peak']/bref['peak']-1
  r['ratios']={k:t['mm']/bref['cases'][k]['mm'] for k,t in r['cases'].items()}
  out[a+b]=r
  if verbose and a==b:print(arm,a,b,round(r['grams'],2),round(r['peak'],2),round(abs(r['static'][1]),3),np.round(list(r['ratios'].values()),3))
 if verbose:
  best=sorted([(round(t['grams'],2),k,round(t['worst_change'],4),round(max(t['ratios'].values()),3)) for k,t in out.items() if t['worst_change']<=0. and t['mass_change']<0])
  print('viable',len(best),best[:6])
 return out
if __name__=='__main__':
 for a in 'FL':compare(a,*sys.argv[1:])
