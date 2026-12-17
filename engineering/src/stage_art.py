"""Assembly details, service views and illustrative trial scenes.
Used by photo.py. All views are orthographic, in mm. Fixture boxes are only spatial gauges."""
from stages import *
from desk import clamps,keepout,slab
from trial import testset,history
def assembly(group,eye,cap=False,armid='F',screw=0.,spread=None,size=(1070,900),wires=None,tps=None,z=None,origin=None,span=None):
 group=set(group)
 for key in list(group):
  if len(key)==2 and key[0]=='M' and key[1].isnumeric():
   group.update([key+'H',key+'I'])
 def focus(k,v):
  q=k[1:]
  if k in fasteners():q=fasteners()[k]['through'][1:]
  if k.startswith('F6casebolt') and '50' in group and '40' in group:return False
  return q in group or (q.startswith('PCB') and 'PCB' in group) or (v['group']=='plug' and wires and any(j in k for j in wires[0]))
 p=arm(armid,showcap=cap,accent=True,leads=False,plugs=wires is not None,choose=focus)
 ns=fk(SHOW)
 ret={}
 for k,f in p.items():
  b=fasteners().get(k)
  part=(b['through'] if b else k)[1:]
  if b and tps is not None and b['application'] not in tps:continue
  shift=np.zeros(3)
  if spread:
   part='PCB' if part.startswith('PCB') else part
   shift+=spread.get(part,[0.,0.,0.])
  if b:
   ax=ns[int(b['node'])][:3,:3]@A([float(b['axis_'+d]) for d in 'XYZ'])
   shift+=ax*screw
  ret[k]=f.move(shift)
 if wires:
  for k,s in cables(armid,SHOW,bank(armid)).items():
   if k not in wires[1]:continue
   if z is not None:
    cum=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(s,axis=0),axis=1))]
    s=s[(cum>z[k][0])&(cum<z[k][1])]
   ret[armid+'_'+k]=Ref(tube(s,2. if k=='CAM' else 1.6),T(0,0,0),'cam' if k=='CAM' else 'wire')
 return ret,dict(eye=eye,size=size,bleed=1.11,origin=origin,span=span)
def tablebase(clipped=True):
 p,opt=assembly('00 01 02 M1 M1H M1I PCB'.split(),(-1.05,-.87,.42),False,screw=0.,size=(1150,840),wires=(['J1'],['01']) if clipped else None)
 for k,v in clamps().items():p[k]=Ref(v,T(0,0,0),'guide')
 for k,v in keepout().items():
  if k=='driver':continue
  p[k]=Ref(v,T(0,0,0),'cam' if k=='USB' else 'highlight')
 p['deck']=Ref(slab(-65.,-66.,-24.,62.,66.,0.),T(0,0,0),'frost')
 return p,opt
def case(n,phase='lift',eye=(.8,-1.25,.56),both=False):
 tr=testset()[n];h=history(tr,25)
 j=h['stage_names'].index(phase)
 ii=np.where(h['stage']==j)[0];i=ii[len(ii)//2] if phase=='transfer' else ii[-1]
 q=h['q'][i];w=h['width'][i]
 p=arm('F',q,w)
 if both:p.update(arm('L',h['leader'][i],w,base=T(0,500,0)))
 p['item']=Ref(tm.creation.box(extents=tr.object),h['box'][i],'sample')
 if tr.lip:p['divider']=Ref(slab(107.,-9.,0.,tr.lip,9.,26.),np.eye(4),'obstacle')
 else:
  for side in [1,-1]:
   m=tr.homebox(side)
   p['plate'+str(side)]=Ref(tm.creation.box([53.,tr.platform,32.]),m@T(0,-tr.object[1]/2.-tr.platform*.5,0),'obstacle')
 return p,dict(eye=eye,size=(1520,925) if both else (1200,920),bleed=1.14,ground=True,meta={'tip':h['tip'][i],'box':h['center'][i]})
def frame_tool():
 keep='F50 F52 F6servo13 F6servo18 F6horn F6casebolt41 F6casebolt46 F6casebolt47 F6casebolt48'
 return {k:v for k,v in tool(accent=True).items() if k in keep.split() or k.startswith('F5bolt')}
def qplate(num):
 data=registry('Q')
 meta=text_json(TMP/os.environ.get('UH_ACTIVE_STUDIO','veil_studio')/'centers.json')
 p={}
 for name,m in meta.items():
  k=name.split(' - ')[0]
  if k not in data:continue
  plate=m['plate']
  if plate!=num:continue
  mesh=data[k]['mesh'];u=A(m['source']);bb=pts(u,mesh.vertices)
  a,b=bb.min(0),bb.max(0)
  base=-A(m['bed_to_mesh'])
  mat=T(base)@u
  p[k]=Ref(mesh,mat,'follower' if num==11 else 'drive' if num==2 else 'tool')
 return p,dict(eye=(0,-.52,1.),size=(1360,960) if num==1 else (1350,920),bleed=1.12)
def extension():
 data=text_json(Path('03_analysis/reach/extrema.json'))['all']['geometry']['q']
 return arm('F',list(data[:5])+[41.475]),dict(eye=(0,-1,0),size=(1880,690),bleed=1.1)
def camera_space():
 g=inv(fk(SHOW)[5]@GR0)
 p=tool(w=70.,accent=True)
 ch=pts(g,cables('F',SHOW,bank('F'))['CAM'])
 cum=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(ch,axis=0),axis=1))]
 p['path']=Ref(tube(ch[cum>cum[-1]-71],2.),np.eye(4),'cam')
 p['camera']=Ref(tm.creation.box([30.,32.,25.]),T(0,54.,-24.),'station')
 p['plug']=Ref(tm.creation.box([8.,16.,12.]),T(ch[-1]+[0,8.,0]),'sample')
 p['lens']=Ref(tm.creation.cylinder(radius=6.2,height=1.45,sections=42),T(0.,54.,-12.18),'guide')
 # View from the negative-X side of G with the outlet closest to the camera.
 return p,dict(eye=(-1.,.66,.51),up=(0,1,0),size=(1260,880),bleed=1.12,meta={'exit':ch[-1],'lens':[0.,54.,-11.5],'focus':[0,0,65.]})
def transfer_line(side):
 f=arm('F',showcap=True,accent=True,plugs=True)
 view=fk(SHOW)
 keys=['F40','FM5','F50','F52','F6servo13','F6horn','FM4','F31','F41','F42','F43','FM5H','FM4H','FM4I']
 p={k:v for k,v in f.items() if k in keys or k.startswith(('F_J4','F_J5','F_J6'))}
 if side=='C':p.pop('F41');p.pop('F52')
 if side=='B':p.pop('F42');p.pop('F43')
 for k,v in cables('F',SHOW,bank('F')).items():
  if k in ('45','56') and side=='B':p[k]=Ref(tube(v,1.6),np.eye(4),'wire')
  if k=='CAM' and side=='C':
   z=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(v,axis=0),axis=1))]
   p[k]=Ref(tube(v[z>(z[-1]-257.)],2.),np.eye(4),'cam')
 return p,dict(eye=(.37,1.,.48) if side=='B' else (.49,-1.,.56),size=(1310,940),bleed=1.11)
def test_masses(name):
 PALETTE.update(testblue='#5C95D6',testgold='#F3B130')
 blocks=[tm.load_mesh(str(Path('04_cad/blocks')/(k+'.stl'))) for k in ('B1','B2')]
 if name=='masspair':
  p={k:Ref(m,T(0,y,0.),col) for k,m,y,col in zip(('B1','B2'),blocks,[-37.,37.],['testblue','testgold'])}
  return p,dict(eye=(.88,-.36,.84),bleed=1.1,size=(1420,820),up=(0.,0.,1.),ground=True)
 if name=='massflat':
  from lowdesk import pair
  tr=pair()[1]
 else:tr=testset()[0]
 h=history(tr,25)
 i=np.flatnonzero(h['on'])[160 if name in ('massflat','massfly') else 15]
 q=h['q'][i];w=h['width'][i]
 p=arm('F',q,w)
 p['B2']=Ref(blocks[1],h['box'][i]@R('x',180)@T(0,0,-17),'testgold')
 if name=='massflat':
  return p,dict(eye=(.99,.70,.38),size=(1200,920),ground=True,bleed=1.13)
 if name=='massclose':
  p={k:v for k,v in p.items() if np.linalg.norm(v.verts().mean(0)-h['center'][i])<177.}
  return p,dict(eye=(.87,-.03,.38),size=(1270,894),ground=True,origin=h['center'][i]+[0,0,44],span=202.)
 if name=='massfly':
  p['divider']=Ref(slab(107.,-9.,0.,tr.lip,9.,26.),np.eye(4),'obstacle')
  return p,dict(eye=(.99,.70,.38),size=(1200,920),ground=True,bleed=1.13)
 return p,dict(eye=(.90,.37,.51),size=(1200,920),ground=True,bleed=1.12)
def art(name):
 if name in ('masspair','massclose','massfly','massdown','massflat'):return test_masses(name)
 if name in ['deck','topdeck']:
  p,opts=tablebase()
  if name=='topdeck':opts.update(eye=(0.,0.,1.),up=(1.,0.,0.))
  return p,opts
 if name=='mount':
  return assembly('00 01 M1 M1H M1I'.split(),(.66,1.,.47),screw=8.)
 if name=='pcb':
  return assembly('02 03 PCB'.split(),(-1.04,-.73,-.42),True,screw=7.,spread={'03':[0,0,-9.]})
 if name=='flatpcb':return assembly('02 PCB'.split(),(-1.,0.,0.),True,screw=0.)
 if name=='shoulder':
  return assembly('10 11 M2 M1H M1I M1'.split(),(.88,-1.27,.63),screw=9.)
 if name=='j2drive':
  return assembly('20 M2 M2H M2I M3'.split(),(.33,-1.38,.46),screw=10.)
 if name=='j2idler':
  return assembly('20 M2 M2H M2I M3'.split(),(.35,1.38,.41),screw=9.)
 if name in ['fore1','fore2']:
  return assembly('30 31 M3 M3H M3I M4'.split(),(.2,-1.,.43) if name=='fore1' else (.16,1.,.47),screw=8.5,size=(1320,832))
 if name=='fork':
  return assembly('40 M4 M4H M4I M5 M5H'.split(),(.88,-1.15,.45),screw=8.)
 if name=='roll':
  return assembly('40 M5 M5H 50'.split(),(1.,-.67,.12),screw=0.,tps=['drive','centre','case'],spread={'50':[26,0,-16]})
 if name=='rootL':
  return assembly('M5 M5H 50'.split(),(1.,.52,.38),armid='L',screw=7.,tps=['centre','drive'])
 if name in ['teach1','teach2','teach3']:
  eye={'teach1':(1.08,.54,.32),'teach2':(.78,-1.,.48),'teach3':(.25,1.18,.33)}[name]
  shifts={'51':[19.,0,-21.],'60':[12.,20.,0.]}
  return assembly(('M5H 50 M6 M6H'+(' 51 60' if name!='teach1' else '')).split(),eye,armid='L',screw=8.,spread=shifts if name=='teach3' else None)
 if name in ['back50','front50']:
  return frame_tool(),dict(eye=(0,0,-1.) if name=='back50' else (0,0,1.),up=(0,1,0),size=(1024,1024))
 if name in ('q1','q2','q11'):return qplate(int(name[1:]))
 if name=='ext':return extension()
 if name=='space':return camera_space()
 if name in ['pathB','pathC']:return transfer_line(name[-1])
 if name=='pickup':return case(1,'grip',eye=(.99,-.74,.56))
 if name=='swing':return case(1,'transfer',eye=(.85,-1.,.52))
 if name=='level':return case(4,'grip',eye=(.41,-1.,.32))
 if name=='lift':return case(4,'transfer',eye=(.4,-1.,.33))
 if name=='trio':return case(1,'transfer',eye=(1.25,1.,.69),both=True)
 if name=='cube':return case(6,'grip',eye=(1.12,-.83,.49))
 if name=='cubeup':return case(6,'transfer',eye=(.75,-1.14,.42))
 if name=='tilt':return case(7,'grip',eye=(1.08,1.12,.57),both=True)
 if name=='tiltclose':return case(7,'grip',eye=(.82,-1.12,.31))
 if name=='largebox':return case(8,'grip',eye=(.82,-1.,.39))
 if name=='largepair':return case(8,'grip',eye=(.93,1.,.64),both=True)
 raise KeyError(name)
