"""Pack the engineering viewer in one offline document. No network calls or robot I/O.
The viewer is a presentation derivative. It is never used in CAD, FEM, slicing or clearance tests.
Reads the named STEP subassemblies via the same indexed solid meshes used in the reports.
"""
from stages import *
from trial import history,testset,demand,trigger,grouped
from loftwire import PARENT,FLEX,splines,LIMITS
from desk import clamps,keepout
from scipy.spatial import ConvexHull
from PIL import Image
from functools import lru_cache
import base64,io,zlib
BASE=Path('src')
D3=Path('03_analysis')
PL=Path('05_bambu')
CACHE=SCR/'scene.pak'
def b64(z):return base64.b64encode(z).decode('ascii')
def enc(x):
 if isinstance(x,(np.ndarray,np.number)):return x.tolist()
 if isinstance(x,Path):return str(x)
 raise TypeError(type(x))
def js(x):return json.dumps(x,ensure_ascii=False,default=enc,allow_nan=False,separators=(',',':'))
def loadtable(f):
 with open(f,encoding='utf-8-sig') as src:return list(csv.DictReader(src))
TITLES={'00':'底座','01':'迴轉馬達座','02':'XIAO 控制板座','03':'控制板出線延伸蓋','04':'J1 出線延伸蓋','05':'相機線底座延伸蓋',
 '10':'肩部轉座','11':'J2 馬達壓座','13':'相機線肩部延伸蓋','20':'上臂','22':'上臂電纜蓋 A','23':'上臂電纜蓋 B','24':'上臂相機線蓋 A','25':'上臂相機線蓋 B',
 '30':'前臂','31':'J4 馬達壓座','32':'前臂電纜蓋 A','33':'前臂電纜蓋 B','34':'前臂相機線蓋 A','35':'前臂相機線蓋 B',
 '40':'手腕雙軸座','41':'相機線腕部延伸蓋','42':'J5 入線延伸蓋','43':'J5 出線延伸蓋','F50':'夾爪轉接座','52':'相機線出口延伸蓋',
 'F60':'平行夾爪框架','61':'18 齒小齒輪','62':'滑動夾指','63':'齒條','64':'齒條定位銷','65':'軸承內圈墊片',
 'L50':'握把轉接座','51':'示教握把','L60':'示教扳機'}
NAMED={'T74':'74 mm 裝配梳','T82':'82 mm 校對尺','F6servo13':'J6 夾爪馬達','F6servo18':'J6 接頭位置','F6horn':'J6 輸出盤'}
def title(k,d):
 if k in NAMED:return NAMED[k]
 b=fasteners().get(k)
 if b:return b['type']+' × 6  /  '+b['through']
 if d['group']=='PETG':return TITLES[k] if k in TITLES else TITLES[k[1:3]]+(' '+k[3:] if len(k)==4 else '')
 if d['group']=='PCB':return 'XIAO 控制板與介面'
 if d['group']=='plug':return '5264 三芯接頭包絡'
 if k.startswith('rail'):return '光軸  Ø6 × 125 mm'
 if k.startswith('bearing'):return 'MF106  6 × 10 × 3 mm'
 return 'J'+k[2]+' '+dict(motor='匯流排伺服馬達',drive='輸出盤',idler='背面支點')[d['group']]
def fl(t):return np.round(A(t).reshape(-1),7)
def roots(arm):
 b=bank(arm)
 out={}
 for key,(t,v,_) in b.items():
  j='C12' if key=='C12s' else key
  # Limit table interpolation to at most two degrees, 37 uniform arc samples.
  indices=np.unique(np.r_[np.arange(0,len(t),4),len(t)-1,np.argmin(abs(t))])
  vals=v[indices][:,::5]
  a=np.round(vals*50)
  assert np.max(abs(a))<32767
  out[key]=dict(parent=PARENT[j],angle=FLEX[j],angles=t[indices],shape=a.shape,raw=b64(a.astype('<i2').tobytes()))
 if arm=='F':
  paths=splines('F',SHOW,b)
  for k,p in [('CG05',0),('CG52',5)]:
   v=pts(inv(fk(SHOW)[p]),paths[k][[0,-1]])
   out[k]=dict(parent=p,angle=0,angles=[0.],shape=[1,2,3],raw=b64(np.rint(v*50).astype('<i2').tobytes()))
 return out
class Store:
 def __init__(self):
  self.meshes=[];self.match={};self.worst=0.
 def put(self,m):
  v,n,f=normed(m)
  a,b=v.min(0),v.max(0);step=np.maximum(1.e-11,(b-a)/65535.)
  packed=np.rint((v-a)/step).astype('<u2')
  self.worst=max(self.worst,np.max(abs((packed*step+a)-v)))
  assert np.max(f)<len(v)
  blob=packed.tobytes()+np.rint(n*127.).astype('i1').tobytes()
  blob+=bytes((-len(blob))%4)
  blob+=f.astype('<u4' if len(v)>65535 else '<u2').tobytes()
  check=hashlib.sha256(a.tobytes()+b.tobytes()+blob).digest()
  if check in self.match:return self.match[check]
  ident=len(self.meshes);self.match[check]=ident
  self.meshes.append(dict(a=a,step=step,N=len(v),F=len(f),data=b64(blob)))
  return ident
def trials():
 out=[]
 torque=text_json(D3/'reach/trial_torque.json')
 for tr in testset():
  h=history(tr,25);meta=torque[tr.name]
  m=demand(tr,h,100.)
  reserve=m['reserved'];ex=demand(tr,h,100.,text_json(D3/'optional_camera_F.json'))
  clear=np.genfromtxt(D3/'reach'/(tr.name+'_clearance.csv'),delimiter=',',skip_header=1)
  sag=np.genfromtxt(D3/'reach'/(tr.name+'_response.csv'),delimiter=',',skip_header=1)
  assert np.allclose(clear[:,0],h['t']) and np.allclose(sag[:,0],h['t'])
  n=len(h['t'])
  assert n==len(clear)
  # 0..5 joints,6 width,7 phase,8 carrying,9..24 box transform,
  # 25..29 demand,30/31 clearance to table & fixtures,32 Z response,33 camera case
  data=np.column_stack([h['q'],h['width'],h['stage'],h['on'],h['box'].reshape(n,16),reserve,clear[:,[2,6]],sag[:,4],ex['reserved'].max(1)])
  out.append(dict(name=tr.name,x=tr.x,p=tr.platform,down=tr.down,lip=tr.lip,offset=tr.lead_offset,pitch=tr.positions()[0][2],object=tr.object,start=fl(tr.homebox(1)),end=fl(tr.homebox(-1)),
      peak=meta['100']['overall'],cam=meta['optional_camera_F']['overall'],phases=h['stage_names'],hz=25,rows=data.round(6)))
 return out
def add_trials(st,sim):
 # Optional physical PETG blocks on the same three desktop trajectories.
 from block_test import sliced,desktop
 src=text_json(PL/'blocks/mass_time.json')['parts']
 checks=text_json(D3/'blocks/report.json')['cases']
 for key,v in sorted(src.items()):
  code=key[:2]
  m=tm.load_mesh(str(Path('04_cad/blocks')/(code+'.stl')))
  m.apply_transform(R('x',180)@T(0,0,-17))
  assert np.allclose(m.extents,[40.,64.,34.]) and m.is_volume
  idx=st.put(m)
  for j,tr in enumerate(desktop()):
   t=sim[j].copy();rows=t['rows'].copy()
   h=history(tr,100)
   check=checks[tr.name]['cases'][code]
   assert np.allclose(rows[:,:6],h['q'][::4],atol=1.e-5)
   assert np.array_equal(rows[:,8],h['on'][::4])
   assert np.allclose(rows[:,9:25],h['box'][::4].reshape(-1,16),atol=.00001)
   costs=sliced(tr,h,v,stream=True)
   other=sliced(tr,h,v,cam=True,stream=True)
   assert abs(check['nominal']['peak_Nm']-costs.max())<1.e-7
   assert abs(check['additional_cam']-other.max())<1.e-7
   rows[:,25:30]=costs[::4];rows[:,32]=0.;rows[:,33]=other[::4].max(axis=1)
   t.update(name=code+'_'+tr.name,block=code,mesh=idx,grams=v['g'],contactN=check['grip']['nominal']['normal_N'],object=tr.object,peak=costs.max(),cam=other.max(),rows=rows.round(6))
   sim.append(t)
def low_trials(sim):
 from lowdesk import pair,FLAT
 cases=text_json(FLAT/'report.json')['cases']
 for code,index in [('ref',0),('B1',9),('B2',12)]:
  tr=pair()[int(code!='ref')]
  rec=cases[code];template=sim[index].copy()
  h=history(tr,25);n=len(h['t'])
  data=np.genfromtxt(FLAT/(code+'_response.csv'),delimiter=',',skip_header=1)
  dist=np.genfromtxt(FLAT/(tr.name+'_clearance.csv'),delimiter=',',skip_header=1)
  assert np.allclose(data[:,0],h['t']) and np.array_equal(data[:,1],h['on'])
  assert np.allclose(dist[:,0],h['t'])
  assert abs(data[:,2:7].max()-rec['nominal']['peak_Nm'])<.00003
  vals=np.column_stack([h['q'],h['width'],h['stage'],h['on'],h['box'].reshape(n,16),data[:,2:7],dist[:,[2,6]],data[:,9],data[:,-1]])
  assert vals.shape==template['rows'].shape
  template.update(flat=True,lip=None,name=code+'_low',rows=vals.round(6),grams=rec['nominal']['g'],contactN=rec['grip']['nominal']['normal_N'],
      peak=rec['nominal']['peak_Nm'],cam=rec['cam_Nm'],margin=rec['flex']['min_underside_mm_at_yaw']['0.5'])
  sim.append(template)
def add_reference(store,objects):
 from channel import cover,mesh as to_mesh
 import shade
 kinds={}
 for p in objects:
  if p['layer']!='cover':continue
  k=p['k'][1:]
  key=('cam' if k in shade.CAMIDS else 'bus',k in shade.SHORT)
  if key not in kinds:
   short=to_mesh(cover(mark=key[0],short=key[1]),.018,.12)
   assert short.is_volume
   kinds[key]=store.put(short)
  p['referenceMesh']=kinds[key]
 assert len(kinds)==4
def packs():
 st=Store()
 vals=[]
 pm={p['name'].split(' - ')[0]:p for p in loadtable(PL/'parts.csv')}
 print('preparing meshes',flush=True)
 for a in 'FL':
  d={**registry(a),**plugmodels(a)}
  ns=fk(SHOW)
  r=text_json(D3/('anchor_'+a+'.json'))
  mu={k['id']:k['g'] for k in r}
  for k,p in d.items():
   mat=p['tr'];v=p['mesh'];n=p['node']
   mix=p['group']
   color='plug' if mix=='plug' else paint_id(k,p)
   dl=arm_delta(a,k,p,ns[n]@mat,ns)
   stats=pm.get(k)
   plate=int(stats['index']) if stats else None
   tag=title(k,p)
   screw=fasteners().get(k)
   kind='cover' if p['label'] in CAPS else 'screw' if screw else mix
   # Use true hull vertices for the local Z-plane test. No body-body test is done in JS.
   hull=[]
   if n>0:
    raw=A(v.vertices)
    hull=raw[ConvexHull(raw,qhull_options='QJ').vertices].round(3).reshape(-1)
   vals.append(dict(arm=a,k=k,who=tag,part=assigned(k,p),layer=kind,mesh=st.put(v),n=n,mat=fl(mat),color=color,
     fast=screw['type'] if screw else '',m=mu.get(k),plate=plate,hull=hull,explode=dl.round(4),extra=tool_delta(k)))
 for k in ['T74','T82']:
  p=gaugepart(k)
  vals.append(dict(arm='F',k=k,who=NAMED[k],part=k,layer='jig',mesh=st.put(p.mesh),n=5,mat=fl(GR0@p.tr),
   color='sample',fast='',m=None,plate=0,hull=[],explode=[0]*3,extra=[0]*3))
 for no in ('46','47'):
  key='F6casebolt'+no; rec=fasteners()[key]
  shaft=tm.creation.cylinder(radius=1.70,height=77.88,sections=36)
  xyz=[float(rec['seat_'+s]) for s in 'XYZ']
  vals.append(dict(arm='F',k='bit'+no,who='維修孔起子直桿',part=key,layer='jig',mesh=st.put(shaft),n=5,
     mat=fl(T(xyz)@T(0.,0.,float(rec['head_h_mm'])+39.06)),color='sample',fast='',m=None,plate=0,hull=[],explode=[0]*3,extra=[0]*3))
 extras={}
 for key,v in {**clamps(),**keepout()}.items():
  if key!='driver':extras[key]=st.put(v)
 print(len(st.meshes),'worst component quantization mm',st.worst,flush=True)
 assert st.worst<.003
 steps=[]
 for k in STEP_ORDER:
  w,p=step_parms(k,0.);_,t=step_parms(k,1.)
  steps.append(dict(step=k,w=w,begin=p,end=t))
 from armsteps import arm_steps
 idx={p['k']:p for p in vals}
 assert len(idx)==len(vals)
 tracks={a:arm_steps(a,idx,fasteners()) for a in 'FL'}
 def centre(file):
  return [[m,x] for i,(m,x,I) in sorted(grouped(text_json(D3/(file+'.json'))).items())]
 g={'F':centre('anchor_F'),'C':centre('optional_camera_F')}
 basic='--motion' not in sys.argv
 meta={} if basic else text_json(D3/'reach/extrema.json')
 preset={'sample':SHOW} if basic else {'sample':SHOW,'extend':np.r_[meta['all']['geometry']['q'][:5],trigger(40.)],'reach':np.r_[meta['all']['100g_with_margin']['q'][:5],trigger(40.)]}
 sim=[] if basic else trials()
 if not basic:
  add_trials(st,sim)
  low_trials(sim)
 add_reference(st,vals)
 assert st.worst<.003
 PAL=dict(**PALETTE,PA2='#BB4E2B',M3='#2365A7',rack='#57CDC0')
 PAL['sample']='#FFCF4A'
 pack=dict(pal=PAL,meshes=st.meshes,parts=vals,J=list(map(fl,J)),G=fl(GR0),limits=[LIMITS[i] for i in range(1,7)],
           preset=preset,trial=sim,cables={k:roots(k) for k in 'FL'},fixtures=extras,steps=steps,mass=g,
           plates=loadtable(PL/'plates.csv'),screws=fasteners(),tracks=tracks)
 assert sum(p['layer']=='cover' for p in vals)==24
 assert len(pack['plates'])==11
 assert sum(p['plate'] is not None and p['plate']>0 for p in vals)==56
 packed=js(pack).encode('utf-8')
 CACHE.write_bytes(zlib.compress(packed,7))
 print('uncompressed',len(packed),'packed',CACHE.stat().st_size,flush=True)
def poster():
 path=Path('06_design/colors/J_cover.png')
 if not path.exists():path=OUT/'hero2.png'
 data=io.BytesIO()
 im=Image.open(path).convert('RGB')
 im.thumbnail((1620,980))
 im.save(data,format='JPEG',quality=89,subsampling=0,optimize=True)
 return b64(data.getvalue())
def build():
 page=(BASE/'viewer.html').read_text(encoding='utf-8')
 script=(BASE/'viewer.js').read_text(encoding='utf-8')
 d=Path('06_design/conceal/poses')
 if (d/'result.json').is_file():
  sn=[text_json(d/(key+'.json'))['snaps'] for key in text_json(d/'result.json')['paths']]
  assert len(sn)==10 and all(len(v)==7 for v in sn)
  script=script.replace('/*POSES*/[]',js(sn))
 from hue_map import factory
 from duotone import colors
 names={}
 for r in loadtable(PL/'parts.csv'):
  key=r['name'].split()[0]
  if key[0] not in 'FL':continue
  c=factory(key);name,_,zh,hue=colors[c];names[key]=dict(hue=hue,title=name[:2]+' '+zh+'色')
 assert len(names)==56
 script=script.replace('/*HUES*/{}',js(names))
 module=b64((BASE/'vendor'/'three.module.min.js').read_bytes())
 license=(BASE/'vendor'/'THREE-LICENSE.txt').read_text(encoding='utf-8')
 h=page.replace('@@POSTER@@',poster()).replace('@@PAYLOAD@@',b64(CACHE.read_bytes())).replace('@@THREE@@',module).replace('@@CREDITS@@',license).replace('@@SCRIPT@@',script)
 assert '@@' not in h
 out=Path('UnseenHand.html');out.write_text(h,encoding='utf-8')
 print(out,out.stat().st_size,flush=True)
if __name__=='__main__':
 if '--page' not in sys.argv:packs()
 if '--pack' not in sys.argv:build()
