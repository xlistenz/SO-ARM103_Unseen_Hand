"""Physical assembly rehearsals. Q15 and Q16 share the final socket and key geometry.
A positive initial offset is the moving part's position before seating.
Stepped meshes are supplemented with exact OCCT Boolean checks at intentional contacts."""
from order import *
from jig import comb,gauge
from gripper import RACK_SHIFT,jaw,mesh,go,seat,translate_jaw,rack,src,solid,cz,box,frame,item
from tool_check import common
from OCP.gp import gp_Trsf
from functools import lru_cache
def initial(width=74.,offset=RACK_SHIFT):
 d=staged(width)
 for k in ['F63R','F63L']:
  d[k]=Item(d[k].m.copy().apply_translation([0.,offset*(1. if k=='F63R' else -1.),0.]))
 d['T74']=Item(mesh(comb()))
 return d
def describe(v,quiet=False):
 name=min(v,key=lambda k:v[k]['minimum']) if v else '-'
 return str(name)+(' %.3f'%v[name]['minimum'] if v else ' >cap')
def main():
 report={}
 width=74.
 def keep(context,parts,who,normal,initial,step,allowed=(),cap=.75):
  r=travel(parts,who,normal,initial,step,cap)
  diff={k:v for k,v in r.items() if v['contacts'] and k not in allowed}
  print(context,describe(r),list(diff),flush=True)
  assert not diff,diff
  report[context]=dict(translation_from=initial,step_limit=step,min_clipped=cap,allowed_contacts=list(allowed),pair_distances=r)
  return r
 d=initial()
 grips=['F62R','F62L'];racks=['F63R','F63L'];rods=['rail1','rail2']
 fixed=['F60','bearing1','bearing2','F65R','F65L','bearing_bolt18','bearing_bolt-18']
 keep('01_rods',d,rods,grips,[128.,0,0],.50,cap=.30)
 keep('02_gauge',d,['T74'],grips+rods,[0,0,81.],.25)
 for k in racks:
  keep('03_drop_'+k,d,[k],grips+rods+['T74'],[0,0,-10.],.05,[k+' / F62'+k[-1]])
 pack=grips+rods+racks+['T74']
 r=keep('04_lower',d,pack,fixed,[0,0,19.],.075,['rail1 / F60','rail2 / F60'])
 assert all(r[k+' / bearing'+str(i+1)]['minimum']>.25 for i,k in enumerate(racks))
 keep('05_remove_T74',d,['T74'],grips+rods+racks+fixed,[0,0,82.],.20)
 d=staged(width)
 for k,sign in zip(racks,[1.,-1.]):
  # Reverse the report parametrization so the last computed state is the start.
  keep('06_seat_'+k,d,[k],grips+rods+fixed,[0.,sign*RACK_SHIFT,0.],.02,[k+' / F62'+k[-1]])
 for k in ['F64R','F64L']:
  keep('07_pin_'+k,d,[k],grips+rods+racks+fixed,[0.,0.,-30.],.10,[k+' / F62'+k[-1]],cap=1.5)
 d=staged(82.)
 d['T82']=Item(mesh(gauge()).apply_translation([0.,0.,57.]))
 keep('08_spacer',d,['T82'],grips+rods+racks+fixed,[0.,0.,25.],.25,['T82 / F62R','T82 / F62L'])
 closed=grips+rods+racks+fixed+['F64L','F64R','T82']
 keep('09_drive',d,closed,['F61','F6screw','F6horn','F6servo13','F50'],[0,0,16.],.05,['F60 / F6servo13'])
 report['10_front']={}
 for end in ['42','49','50']:
  k='F6casebolt'+end
  v=driver(k);data=sorted((v.distance(d[p]),p) for p in closed if v.lower(d[p])<12.)
  print(k,data[:2],flush=True);assert data[0][0]>.12
  report['10_front'][k]=data
 # Which openings allow a 3.90 mm diameter straight tool and screw-head passage?
 rr=[]
 for w in np.arange(0.,84.01,.25):
  for k in grips+racks+['F64L','F64R']:
   d[k].update(T((w-82.)*(.5 if k.endswith('R') else -.5),0.,0.))
  row=[]
  for end in ['42','49','50']:
   k='F6casebolt'+end
   v=driver(k)
   row.append(min([v.distance(d[p]) for p in closed if p!='T82' and v.lower(d[p])<1.]+[1.]))
  rr.append([w,*row])
 z=A(rr);passed=z[np.min(z[:,1:],axis=1)>.10,0]
 report['driver_limits']=dict(diameter=3.90,without_gauge=True,min_distance=.10,openings=intervals(passed,.25))
 print('usable intervals',report['driver_limits'],flush=True)
 with (OUT/'front_access.csv').open('w',encoding='utf-8-sig',newline='') as f:
  b=csv.writer(f);b.writerow(['w','42_capped1','49_capped1','50_capped1']);b.writerows(rr)
 save_json(OUT/'assembly_sequence.json',report)
def exact():
 from finish import ready
 m=seat(5);s=go(ready('F62R'),m);k=go(rack(),seat(6));n=go(src('100'),seat(44))
 results=[]
 def case(name,a,b,v,norm=True):
  m=a.translate(tuple(v));v0=common(m,b)
  print(name,v,round(v0,7),flush=True)
  results.append([name,v,v0])
  if norm:assert v0<.00005
  else:assert v0>.01
 for d in [4.5,2.5,1.,.50,.2,0.]:
  case('key approaching shifted',k,s,[0.,RACK_SHIFT,-d])
 for d in np.arange(.0,.85,.07):case('key to seat',k,s,[0.,d,0.])
 for d in [8.,6.,4.5,3.1,2.5,1.5,.5,.10,0.]:
  case('nail vs jaw',n,s,[0.,0.,-d])
  case('nail vs rack',n,k,[0.,0.,-d])
 case('direct pull after locking, expected stop',k,s,[0.,0.,-.3],False)
 for d in [.25,.38,.50,.54,.60]:
  case('blocked lateral key release with nail',k,n,[0.,d,0.],False)
 for d in [1.,2.]:
  case('unshifted rack at flange, wrong order',go(k,translate_jaw(74.)),item(22),[0.,0.,d],False)
 save_json(OUT/'key_motion_occt.json',dict(note='Right jaw in G, origin unchanged at 84 mm, except unshifted flange example at 74 mm. Left assembly rotated 180 degrees. Overlap above zero is required in the intentional stop and incorrect-order cases only.',rows=results))
if __name__=='__main__':
 for k in sys.argv[1:]:
  if k=='hand':main()
  if k=='exact':exact()
