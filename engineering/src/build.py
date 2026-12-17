"""Plate manifest and adopted per-part orientation. Reopen the editable 3MF using the installed
Studio CLI. The verification job is an intermediate artifact and is deliberately not delivered.
"""
from printaxis import *
from studio import *
from extrusion import audit
import itertools,shutil
LABEL={
 '00':'Table base','01':'Yaw support','02':'XIAO plate','10':'Turret','11':'Shoulder saddle',
 '20':'Upper arm','30':'Forearm','31':'Wrist saddle','40':'Pitch and roll mount',
 '50':'Gripper carrier','60':'Guide frame','61':'Pinion 18T','62R':'Jaw R D6.2','62L':'Jaw L D6.2',
 '63R':'Rack R','63L':'Rack L','64R':'Rack pin R','64L':'Rack pin L','65R':'Thrust pad R','65L':'Thrust pad L'}
SPECIAL={'L50':'Handle root','L51':'Teaching grip','L60':'Trigger'}
TEST={'Q01':'Slide 6.0','Q02':'Slide 6.1','Q03':'Slide 6.2','Q04':'Slide 6.3',
 'Q05':'Shaft clip','Q06':'MF106 trial','Q07':'Pilots','Q08':'18T and horn','Q12':'Rail sample','Q13':'Cover','Q14':'Bend gauge','Q15':'Jaw socket','Q16':'Rack key'}
from edition import PRIMARY as FULL
TITLES=['00A Orange - fits, rails, clips','00B Orange - motion tests','01 Violet - leader','02 Mint - follower','03L Violet - leader base','03F Mint - follower base','04 Orange - parallel gripper','05 Orange - drive, solid','06L Violet - bus lids','06F Mint - bus and camera lids','00C Mint - branch tests']
SLOTS=[3,3,1,2,1,2,3,3,1,2,2]
PROFILES={'F20':'Z4','L20':'Z4','F30':'Z2','L30':'Z4','F60':'Z1'}
def branch_settings(k,u,args):
 from regions import zones,process
 key={'Q20':'F20','Q21':'F30'}.get(k,k)
 if key not in PROFILES:return []
 code=PROFILES[key]
 args.update(process(key,code))
 if key!='F60':args.update(outer_wall_speed='35,35',inner_wall_speed='56,56',outer_wall_acceleration='900,900')
 if k=='Q21':return []
 items=zones(key,u,code)
 if k=='Q20':
  from regions import region
  return [region('Branch root sample',[-27.,-11.48,0.,13.85,3.5,29.82],u,**items[1]['fields'])]
 return items
def desc(k,d):
 if k in TEST:return TEST[k]
 if k[0]=='Q' and int(k[1:3])>=17:return d['label']
 if k[0]=='Q':return {'09':'Test rack','10':'Test washer','11':'Test nail'}[k[1:3]]+' '+k[3]
 if k in SPECIAL:return SPECIAL[k]
 return LABEL.get(k[1:],{'BUS':'Bus cover','BUS_S':'Bus cover S','CAM':'Camera cover','CAM_S':'Camera cover S'}.get(d['label'],d['label']))
def handle(ident):
 return ident.split(' - ')[0]
def name(k,d):return k+' - '+desc(k,d)
def build(only=None,override=None,assemble=True):
 data={}
 for a in ['Q','F','L']:
  if only is not None and all((ix in (0,1,10))==(a!='Q') for ix in only):continue
  data.update({k:d for k,d in read(a).items() if d['group'] in ['PETG','test']})
 arms={a:fk([0.,5.,4.,24.,2.789,37.]) for a in 'LF'}
 loc={'L':T(85.,125.,0.),'F':T(85.,380.,0.)}
 plates=[(t,[]) for t in TITLES]
 used=set()
 def add(b,k,xy,axis=None,rot=0,group=None,sup=False,brim=0,**kwargs):
  # Numbering of the assemblies stays the same on both of the split base plates.
  if b>4 or b==4 and k[0]=='F':b+=1
  if only is not None and b not in only:return
  d=data[k];m=d['mesh'];nm=name(k,d)
  if k[0]=='Q':
   u=A(d['orientation']);group=d['mode'];sup=d['enable']
  else:
   u=DIRS[axis]
   if group is None:group='leader' if k[0]=='L' else 'load'
  args=dict(group=group,support=sup,brim=brim,**kwargs)
  info=dict(axis=axis,rot=rot,xy=xy)
  if override is not None:override(k,args,info)
  if info['axis'] is not None:u=DIRS[info['axis']]
  if group=='cover' and k[0]!='Q':
   from cowlprint import settings,choose,xy
   u,args=settings(k,choose(k))
   info.update(xy=xy(k),rot=0)
  u=R('z',info['rot'])@u
  z=branch_settings(k,u,args)
  o=m.copy().apply_transform(u);assert o.is_volume,k
  pose=None
  if assemble:
   if k[0]=='Q':
    # Put the two test sets in front of the assembly, no overlaps.
    pose=T(info['xy'][0]+(2 if b==10 else b)*280.,info['xy'][1]-228.,.5*o.extents[2])@T(-o.bounds.mean(axis=0))
   else:pose=loc[k[0]]@arms[k[0]][d['node']]@d['tr']@inv(u)
  plates[b][1].append(dict(name=nm,mesh=o,xy=info['xy'],settings=profile(**args),source=u,pose=pose,zones=z,filament=SLOTS[b]))
  assert k not in used;used.add(k)
 # Calibration samples. Group by physical test and layer height.
 for i in range(4):add(0,'Q0'+str(i+1),(63.,174.-24*i))
 add(0,'Q05',(107.,153.))
 add(0,'Q06',(148.,155.),support_on_build_plate_only=1)
 add(0,'Q07',(204.,167.))
 add(0,'Q12',(60.,72.),brim=3)
 add(0,'Q13',(109.,72.))
 add(0,'Q14',(197.,95.))
 add(0,'Q15',(150.,99.),support_on_build_plate_only=1)
 add(1,'Q08',(128.,128.),rot=10)
 add(1,'Q09A',(110.,161.));add(1,'Q09B',(146.,96.))
 add(1,'Q10A',(102.,128.));add(1,'Q10B',(154.,128.))
 add(1,'Q11A',(136.,161.));add(1,'Q11B',(120.,96.))
 add(1,'Q16',(93.,96.))
 # Leader. The broad original flats are down, teeth and holes have their own process.
 add(2,'L20',(96.,48.),'y',sup=True)
 add(2,'L30',(96.,124.),'-y',sup=True)
 add(2,'L51',(65.,202.),'-y',sup=True,group='load',sparse_infill_density='20%',support_threshold_angle=27,support_interface_top_layers=2,support_object_xy_distance=.45,outer_wall_speed='34,34',inner_wall_speed='52,52')
 add(2,'L60',(142.,202.),'-z',group='trigger',sup=True,wall_loops=6,outer_wall_speed='33,33',inner_wall_speed='52,52')
 add(2,'L40',(205.,51.),'-x',rot=90,sup=True,brim=3.5,group='fixed')
 add(2,'L11',(205.,117.),'-x',sup=True)
 add(2,'L31',(205.,162.5),'-x',sup=True,support_on_build_plate_only=1)
 add(2,'L50',(205.,216.),'x',sup=True,brim=3)
 # Follower. Keep the right-hand lane for tall parts.
 add(3,'F20',(95.,72.),'y',sup=True)
 add(3,'F30',(95.,182.),'-y',sup=True)
 add(3,'F40',(206.,65.),'-x',rot=90,sup=True,brim=3.5)
 add(3,'F11',(206.,144.),'-x',sup=True)
 add(3,'F31',(206.,201.),'-x',sup=True,support_on_build_plate_only=1)
 # Separate the 37 h base plate, retain a single filament each, visibly different voltage marks.
 for i,a in enumerate('LF'):
  add(4,a+'00',(116.,181.),'z',group='fixed',sup=True,brim=3.)
  add(4,a+'01',(80.,83.),'-y',group='fixed',sup=True,brim=3.)
  add(4,a+'10',(149.,83.),'x',group='load',sup=True)
  add(4,a+'02',(205.,124.),'-x',rot=0,group='leader',sup=True,brim=4.5)
 # End effector and transmission.
 add(5,'F60',(128.,190.),'z',group='bearing',brim=3.,sup=True,support_on_build_plate_only=1)
 add(5,'F62R',(62.,93.),'-z',group='bearing',sup=True,support_on_build_plate_only=1,wall_loops=6)
 add(5,'F62L',(132.,93.),'-z',group='bearing',sup=True,support_on_build_plate_only=1,wall_loops=6)
 add(5,'F52',(197.,41.),'-z',group='cover')
 add(5,'F50',(201.,96.),'z',group='bearing',sup=True,brim=4.)
 add(6,'F61',(128.,128.),'-z',rot=10,group='drive')
 for i,k in enumerate('RL'):
  add(6,'F63'+k,(128.,167.-i*78.),'x',group='drive')
  add(6,'F64'+k,(82.+92.*i,145.),'x',group='drive')
  add(6,'F65'+k,(82.+92.*i,111.),'z',group='drive')
 # Removable shrouds with individual placement in cowlprint.py. Three short recessed bars indicate bus, ring indicates CAM.
 for i,a in enumerate('LF'):
  y=145.+32.*i
  for j,k in enumerate(['03','04','42','43']):add(7+i,a+k,(65.+42.*j,y),'-z',group='cover')
  for j,k in enumerate(['22','23','32','33']):add(7+i,a+k,(65.+42.*j,y-32.),'-z',group='cover')
 for j,k in enumerate(['05','24','25','34','35']):add(8,'F'+k,(44.+j*42.,82.),'-z',group='cover')
 for j,k in enumerate(['13','41']):add(8,'F'+k,(107.+j*42.,114.),'-z',group='cover')
 for j,lab in enumerate('ABC'):
  add(9,'Q17'+lab,(61.+67.*j,201.))
  add(9,'Q18'+lab,(61.+67.*j,155.))
 add(9,'Q19',(61.,84.),support_on_build_plate_only=1,wall_loops=6)
 add(9,'Q20',(128.,84.))
 add(9,'Q21',(195.,84.))
 if only is None:assert used==set(data),(set(data)-used,used-set(data))
 return [p for p in plates if p[1]]
def plate_check(plates):
 margins={}
 for tag,items in plates:
  boxes=[];near=1000.
  for i in items:
   brim=float(i['settings']['brim_width']) if i['settings']['brim_type']!='no_brim' else 0.
   ext=i['mesh'].extents[:2]*.5+brim
   x=A(i['xy'])
   box=x+np.stack([-ext,ext])
   assert np.min(box)>=2.2 and np.max(box)<253.8,(tag,i['name'],box)
   assert box[0,0]>20. or box[0,1]>30.,(i['name'],box[0])
   for label,old in boxes:
    sep=np.maximum(box[0]-old[1],old[0]-box[1]).max()
    assert sep>1.55,(tag,i['name'],label,sep)
    near=min(near,sep)
   boxes.append((i['name'],box))
  margins[tag]=round(near,3)
  print(tag,len(items),'gap',round(near,2),flush=True)
 return margins
def stage(folder,only=None,override=None):
 folder.mkdir(exist_ok=True)
 ps=build(only,override)
 plate_check(ps)
 from palette import triple
 pose=pack(folder/'input.3mf',ps,triple())
 save_json(folder/'centers.json',pose)
 return ps
def save_and_check(folder,write=True):
 if write:studio(folder,'input.3mf',FULL,prefix='save')
 r=studio(folder,FULL,'sliced.3mf',0)
 audit(folder,'sliced.3mf',save_paths=True)
if __name__=='__main__':
 mode=sys.argv[1];loc=TMP/sys.argv[2] if len(sys.argv)>2 else TMP/'project'
 ps=list(map(int,sys.argv[3:])) or None
 if mode in ['stage','all','save']:stage(loc,ps)
 elif mode=='test':plate_check(build(ps))
 if mode=='save':studio(loc,'input.3mf',FULL,prefix='save')
 if mode in ['all','check']:save_and_check(loc,mode=='all')
