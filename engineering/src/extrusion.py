"""Read Studio's local verification cache; integrate part-only E lengths, centroid, and second moments.
Spool diameter 1.75 mm and 1.27 g/cm^3 from project. Relative extrusion only; no print data transmitted."""
from studio import *
from collections import defaultdict,Counter
from frames import inv,pts
import re,csv
WORD=re.compile(r'([XYEFZ])(-?(?:\d*\.?\d+))')
A=np.asarray
def md(node):
 return {v.get('key'):v.get('value') for v in node.findall('metadata') if v.get('key')}
def settings(z):
 m=ET.fromstring(z.read('Metadata/model_settings.config'))
 conf=json.loads(z.read('Metadata/project_settings.config'))
 objects={int(o.get('id')):md(o) for o in m.findall('object')}
 plates={};identity={}
 for p in m.findall('plate'):
  d=md(p)
  number=int(d['plater_id'])
  inst=[md(q) for q in p.findall('model_instance')]
  for o in inst:identity[int(o['identify_id'])]=objects[int(o['object_id'])]['name']
  plates[number]=dict(name=d['plater_name'],items={int(o['identify_id']):objects[int(o['object_id'])] for o in inst})
 return conf,plates,identity
def parse(text,retain=False,label_stream=None):
 # absolute XYZ, relative extrusion. Discard custom start/end, retract & wipe-only blocks.
 assert 'M83' in text and '; CHANGE_LAYER' in text
 x=y=z=f=0.;h=.20;cl=None;kind=None;obj=0;wide=.42
 bypart=defaultdict(list);extras=defaultdict(list);counts=Counter();fsecs=Counter();marks=set()
 for s in text[text.index('; CHANGE_LAYER'):].splitlines():
  if s.startswith('; MACHINE_END_GCODE_START'):break
  if s.startswith(';'):
   if s.startswith('; Z_HEIGHT:'):cl=float(s[11:])
   elif s.startswith('; LAYER_HEIGHT:'):h=float(s[15:])
   elif s.startswith('; OBJECT_ID:'):obj=int(s[12:])
   elif s.startswith('; FEATURE:'):kind=s[10:].strip()
   elif s.startswith('; LINE_WIDTH:'):wide=float(s[13:])
   continue
  if len(s)<4 or s[:3] not in ('G0 ','G1 ','G2 ','G3 '):continue
  a,b=x,y
  code=s.split(';',1)[0]
  v=dict(WORD.findall(code))
  if 'F' in v:f=float(v['F'])
  if 'Z' in v:z=float(v['Z'])
  if 'X' in v:x=float(v['X'])
  if 'Y' in v:y=float(v['Y'])
  if 'E' not in v or kind in (None,'Custom'):continue
  e=float(v['E'])
  if e<=0 or (x==a and y==b):continue
  if s[1] in '23':raise RuntimeError('Extruding arc; switch off arc fitting')
  if abs(z-cl)>.011:marks.add('height_delta')
  row=((a+x)*.5,(b+y)*.5,float(cl)-h*.5,x-a,y-b,e,h,wide)
  extra=any(w in kind.lower() for w in ('support','skirt','brim','prime tower','wipe tower'))
  if extra:extras[(obj,kind)].append(row)
  else:
   bypart[obj].append(row)
   if label_stream is not None:label_stream[obj].append(kind)
  counts[(obj,kind)]+=e
  fsecs[obj]+=math.hypot(x-a,y-b)/max(1.,f)*60
 return {i:A(r) for i,r in bypart.items()},{i:A(r) for i,r in extras.items()},counts,fsecs,sorted(marks)
def measure(r,scale,meta):
 center=r[:,:3];dv=np.column_stack([r[:,3],r[:,4],np.zeros(len(r))])
 g=r[:,5]*scale
 # map plate coordinates back to the original local part frame
 m=inv(A(meta['source'])) if meta.get('source') is not None else np.eye(4)
 c=pts(m,center+meta['bed_to_mesh'])
 delta=dv@m[:3,:3].T
 mass=g.sum()
 mu=(g@c)/mass
 d=c-mu
 S=d.T@(d*g[:,None])+delta.T@(delta*g[:,None])/12
 I=np.eye(3)*np.trace(S)-S
 return dict(g=mass,com=mu,inertia=I,segments=len(r),layers=len(np.unique((r[:,2]+r[:,6]/2).round(4))),line_height_min=r[1:,6].min(),line_height_max=r[:,6].max(),max_bed_delta=max((A(meta['box'])[0]-center.min(axis=0)).max(),(center.max(axis=0)-A(meta['box'])[1]).max()))
def audit(folder,archive='results.3mf',dest=None,result='check-result.json',save_paths=False):
 folder=Path(folder)
 with zipfile.ZipFile(folder/archive) as z:
  config,plates,identity=settings(z)
  centers=text_json(folder/'centers.json')
  density=float(config['filament_density'][0]);dia=float(config['filament_diameter'][0])
  scale=math.pi*.25*dia**2*density*.001
  full=text_json(folder/result)
  st={p['id']:p for p in full['sliced_plates']}
  report={};pieces={}
  for j,plate in sorted(plates.items()):
   items=plate['items'];q=st[j]
   g=q['filaments'][0]['total_used_g']
   sec=q['total_predication'];msec=q['main_predication']
   text=z.read(f'Metadata/plate_{j}.gcode').decode('utf-8')
   by,extra,qty,est,err=parse(text)
   nozzle=A([float(a) for a in config['extruder_offset'][0].split('x')])
   for path in (*by.values(),*extra.values()):path[:,:2]+=nozzle
   emass=sum(v[:,5].sum()*scale for v in extra.values())
   mass=sum(v[:,5].sum()*scale for v in by.values())
   print(j,plate['name'],round(g,3),'parts',round(mass,3),'sup+brim',round(emass,3),'delta',round(g-mass-emass,3),list(by),err,flush=True)
   if set(by)!=set(items):print('part mapping issue',by.keys(),items.keys(),flush=True)
   report[j]=dict(name=plate['name'],objects=len(items),plate_g=g,net_g=mass,extra_g=emass,delta_g=g-mass-emass,time_s=sec,model_time_s=msec,warnings=q['warning_message'],notes=err,
     extras={str(i)+' '+k:r[:,5].sum()*scale for (i,k),r in extra.items()})
   for i,r in by.items():
    k=identity[i]
    meta=centers[k]
    a=measure(r,scale,meta)
    a.update(plate=j,identify_id=i,source=k,plate_s=sec,model_share_s=msec*est[i]/sum(est.values()),
      extra_g=sum(v[:,5].sum()*scale for (n,_),v in extra.items() if n==i),feature_g={label:e*scale for (ix,label),e in qty.items() if ix==i})
    if save_paths:
     cache=folder/'paths';cache.mkdir(exist_ok=True)
     np.save(cache/(k+'.npy'),r.astype('f4'))
    pieces[k]=a
   if save_paths:
    for (i,kind),r in extra.items():np.save(cache/(str(j)+'_'+str(i)+'_'+kind.replace(' ','_')+'.npy'),r.astype('f4'))
  data={'plates':report,'parts':pieces,'computed_density_g_cm3':density,'diameter_mm':dia,'compare':'Line midpoints and distributed segment mass; plate time from Studio, object seconds apportioned by nominal extrusion times.'}
  if dest is None:dest=folder/'weights.json'
  save_json(dest,data);return data
if __name__=='__main__':
 a=audit(TMP/sys.argv[1],*(sys.argv[2:4]),save_paths=True)
 for k,t in a['parts'].items():print(k,round(t['g'],3),round(t['extra_g'],3),np.round(t['com'],2),t['layers'])
