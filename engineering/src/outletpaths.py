"""Conservative lead exit corridor for disassembly with selected obstructions removed.
The swept cuboid contains all intermediate positions of a straight withdrawal.
All measurements are plug envelopes, not claims about the delivered connector.
"""
from service import *
def test(a):
 d=installed(a);w=topose(d,SHOW)
 objs={k:Item(t['mesh']) for k,t in d.items()}
 for k,t in objs.items():t.update(w[k])
 objs.update(fixtures(a))
 removed=[[],['22'],['33'],['22','33'],['32'],['32','42'],['42','43']]
 cases=[]
 for mode in ['installed','without22','without33','without22_33','without32','without32_42','without42_43','wrist_detached','upper_detached']:
  if len(cases)<7:
   mask={a+k for k in removed[len(cases)]}
  elif mode=='wrist_detached':
   mask={k for k in objs if k not in d or d[k]['node']<4}|{a+n for n in ['42','43','M4H','M4I','J4Z']}
  else:
   mask={k for k in d if d[k]['node']>=2 and k not in {a+n for n in ['M2H','M2I','J2Z']}}
  part={k:v for k,v in objs.items() if k not in mask}
  scan={}
  for gauge in [(8.80,4.2,5.70),(7.8,3.6,5.7)]:
   data=exits(a,d,SHOW,part,gauge)
   focus=[2,3,4,5] if mode=='installed' else [5] if mode in ('wrist_detached','without42_43') else [2] if mode=='upper_detached' else [3] if mode in ['without22','without33','without22_33'] else [4]
   scan[str(gauge)]={k:z[-1][1:] for k,z in data.items() if int(k[1]) in focus}
  print(a,mode,str([(k,round(g,4),b) for k,(g,b) in list(scan.values())[0].items()]),flush=True)
  cases.append(dict(mode=mode,excluded=sorted(mask),min_12mm=scan))
 save_json(D2/('extraction_'+a+'.json'),dict(pose=SHOW,cases=cases,note='Straight swept projection of 7.8 or 8.8 mm wide plugs, no finger or cord. Release and move the lead before withdrawal. Detached subassembly is away from desk, clamp and arm. Does not check the detachment operation itself.'))
if __name__=='__main__':
 for a in 'FL':test(a)
