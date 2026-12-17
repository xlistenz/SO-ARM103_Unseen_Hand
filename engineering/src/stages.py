"""Illustrated assembly offsets. All displacements are display offsets only.
They are not disassembly paths, nor are they included with manufactured parts."""
from illustrate import *
def arm_delta(a,k,v,tr,ns):
 n=v['node']
 s=fasteners().get(k)
 shift=np.array([(0.,0.,0.),(0.,0.,81.),(8.,0.,151.),(94.,0.,152.),(184.,0.,151.),(242.,0.,123.),(298.,0.,140.)][n])
 if k in [a+'01',a+'11',a+'31',a+'02']:shift+=np.array({a+'01':[-30,10,0],a+'11':[35.,0.,0.],a+'31':[30.,0.,0.],a+'02':[-49.,0.,0.]}[k])
 if k=='L51':shift+=[30.,0.,-32.]
 if v['label'] in CAPS:shift+=tr[:3,2]*(20. if k[-2:] not in ['03','05'] else 11.)
 if v['group']=='PCB':shift+=[-64.,0.,0.]
 if s:
  ax=np.array([float(s['axis_'+q]) for q in 'XYZ'])
  shift+=(ns[n][:3,:3]@ax)*15.
  p=s['through']
  shift+=np.array({a+'01':[-30,10,0],a+'11':[35.,0.,0.],a+'31':[30.,0.,0.],a+'02':[-49.,0.,0.],'L51':[30.,0.,-32.]}.get(p,[0.,0.,0.]))
 return shift
def tool_delta(k):
 s=(-1. if k.endswith('L') else 1.)
 if k.startswith('F62'):return np.array([s*55.,0.,100.])
 if k.startswith('F63'):return np.array([s*10.,0.,73.])
 if k.startswith('F64'):return np.array([s*55.,0.,72.])
 if k.startswith('F65'):return np.array([-s*23.,-10.*s,38.])
 if k.startswith('bearing_bolt'):return np.array([(-23. if '-' in k else 23.),(-10. if '-' in k else 10.),53.])
 if k.startswith('bearing'):return np.array([(-23. if '1' in k else 23.),(-10. if '1' in k else 10.),23.])
 if k.startswith('rail'):return np.array([0.,15. if k=='rail1' else -15.,109.])
 if k.startswith('F5bolt'):return np.array([0.,0.,-56.])
 if k in ['F61']:return np.array([0.,0.,32.])
 if k=='F6screw':return np.array([0.,0.,53.])
 if k=='F6horn':return np.array([0.,0.,-12.])
 if k.startswith(('F6servo','F_J6')):return np.array([0.,0.,-32.])
 if k.startswith('F6casebolt'):return np.array([0.,0.,-108. if k[-2:] in ['41','46','47','48'] else 19.])
 if k in ['F50','F52']:return np.array([-16. if k=='F52' else 0.,0.,-60.])
 if k.startswith(('FM5','FJ5')):return np.array([0.,0.,-88.])
 return np.zeros(3)
def exploded(a='F',q=SHOW,level=1.,**kw):
 p=arm(a,q,leads=False,accent=True,plugs=False,**kw)
 ns=fk(q);d=registry(a)
 return {k:f.move(level*arm_delta(a,k,d[k],f.tr,ns)) for k,f in p.items()}
def extool(level=1.,**kw):
 return {k:f.move(level*tool_delta(k)) for k,f in tool(accent=True,plugs=False,**kw).items()}
def plate(k):
 d=registry('F')
 return d.get(k,registry('L').get(k))
def shorten(a,q,parts):
 return {k:v for k,v in parts.items() if k.startswith(a)}
def joint(a,j,eye=(0.,0.,1.)):
 # Registration subassemblies. Show only the relevant printed support, fasteners and motor.
 data=registry(a)
 p=arm(a,leads=False,plugs=False,showcap=False,accent=True)
 ns=fk(SHOW)
 if j=='base':
  return {k:v for k,v in p.items() if data[k]['node']==0 or k in [a+'J1Z',a+'M1H',a+'M1I']}
 if j=='handle':
  return {k:v for k,v in p.items() if data[k]['node']>=5}
 if j=='wrist':
  z={a+'40',a+'M5',a+'M5H',a+'J5Z',a+'50',a+'M6','F6servo13','F6horn'}
  return {k:v for k,v in p.items() if k in z or k.startswith(('F5bolt','F6casebolt')) and k[-2:] not in ['42','49','50'] or k in fasteners() and fasteners()[k]['through']==a+'40' and fasteners()[k]['type']=='PA2'}
 return {k:v for k,v in p.items() if data[k]['node'] in [j-1,j] and assigned(k,data[k])[:3] not in ['F60','FM6']}
def install_driver(end):
 q=[0.,-17.,18.,30.,-138.2 if end=='46' else -36.2,41.475]
 from pathlib import Path
 p=arm('F',q,leads=False,plugs=False,showcap=False,accent=True,base=inv(fk(q)[4]))
 z={'F40','FM5','FM5H','FJ5Z','F50','F6servo13','F6horn','F40A1','F40A2'}
 out={k:v for k,v in p.items() if k in z or k.startswith('F5bolt') or k.startswith('F6casebolt') and k[-2:] in ['41','46','47','48']}
 spec=text_json(Path('02_mechanism/driver_clearance_3.4.json'))['F6casebolt'+end]
 tm0=J[5]@R('z',q[4])@GR0@T(spec['pos'])
 out['shaft']=Ref(tm.creation.cylinder(radius=1.70,height=77.88,sections=36),tm0@T(0,0,-39.06),'highlight')
 out['tool']=Ref(tm.creation.cylinder(radius=2.45,height=24.,sections=36),tm0@T(0,0,-90.),'guide')
 return out
def pair(n,staged=False):
 delta=T(0.,250.,0.)
 q=SHOW.copy()
 if staged:q[1:4]=[-13,8,27]
 l=arm('L',q,40.,base=delta)
 f=arm('F',q,40.,base=T(0.,-250.,0.))
 if staged:
  f['box']=Ref(tm.creation.box([40.,40.,42.]),T(0.,-250.,0.)@fk(q)[5]@GR0@T(0,0,56.5),'frost')
 return {**l,**f}
@lru_cache(2)
def gaugepart(key):
 import cadquery as cq
 from geom import mesh
 raw=cq.importers.importStep(str(Path('04_cad/assembly_tools')/(key+'.step'))).val()
 return Ref(mesh(raw),T(0.,0.,57. if key=='T82' else 0.),'sample')
STEP_ORDER=['seat','rods','comb','loose','drop','release','seatkey','nails','drive','gauge','tight']
def step_parms(stage,t=0.):
 # A common description for figure plates and the interactive guide in tool coordinates.
 # t in [0,1] is the completed portion of the current insertion. No force model.
 assert stage in STEP_ORDER and 0.<=t<=1.
 u=1.-t
 d={}
 def members(keys,dx=0.,dy=0.,dz=0.):
  for k in keys.split():d[k]=[dx,dy,dz]
 jaws='F62L F62R'
 rods='rail1 rail2'
 bolts='bearing_bolt18 bearing_bolt-18'
 fixed='F60 bearing1 bearing2 F65L F65R '+bolts
 pins='F64L F64R'
 drive='F6servo13 F6servo18 F6horn F6screw F61 F50 F6casebolt41 F6casebolt46 F6casebolt47 F6casebolt48'
 fronts='F6casebolt42 F6casebolt49 F6casebolt50'
 width=82. if stage in ['drive','gauge','tight'] else 74.
 if stage=='seat':
  members('F60');members('bearing1 bearing2',dz=11.*u);members('F65R F65L',dz=21.*u);members(bolts,dz=34.*u)
 elif stage=='drive':
  members(drive)
  members('F61',dz=13.*u)
  members('F6screw',dz=26.*u)
 else:
  z=19.*u if stage=='drop' else 16.*u if stage=='tight' else 0.
  members(jaws,dz=z);members(rods,dx=128.*u if stage=='rods' else 0.,dz=z)
  if stage in ['comb','loose','drop','release']:members('T74',dz=z+(81.*u if stage=='comb' else 82.*t if stage=='release' else 0.))
  if stage not in ['comb','loose','rods']:members(fixed,dz=z if stage=='tight' else 0.)
  if stage not in ['rods','comb']:
   k=.84 if stage in ['loose','drop','release'] else .84*u if stage=='seatkey' else 0.
   for s in [-1,1]:members('F63'+('R' if s>0 else 'L'),dy=s*k,dz=z-(10.*u if stage=='loose' else 0.))
  if stage in ['nails','gauge','tight']:members(pins,dz=z-(30.*u if stage=='nails' else 0.))
  if stage in ['gauge','tight']:members('T82',dz=z+(25.*u if stage=='gauge' else 0.))
  if stage=='tight':
   members(drive)
   if u<.01:members(fronts)
 return width,d
def instr(stage,t):
 w,delta=step_parms(stage,t)
 refs=tool(w=w,accent=True,plugs=False)
 out={}
 for k,v in delta.items():
  r=(gaugepart(k) if k.startswith('T') else refs[k]).move(v)
  if k.startswith('F64'):r.color='guide'
  if k.startswith('F63'):r.color='rack'
  out[k]=r
 return out
