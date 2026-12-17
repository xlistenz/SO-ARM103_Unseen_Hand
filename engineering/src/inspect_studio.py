"""Reopen audit. Every object, plate, assigned process, machine, mesh and assembly transform
is compared to the authoring input. Inspect the sliced copy independently. Keep only the
editable project, Studio plate previews, numerical audit and comparison summaries in output.
"""
from build import *
from extrusion import settings,md
from frames import inv,pts
from collections import Counter
from PIL import Image
from io import BytesIO
import csv,re,os
D5=Path('05_bambu')
def equivalent(a,b):
 if a==b:return True
 try:return abs(float(a)-float(b))<1e-6
 except (TypeError,ValueError):return False
def mid(node):
 return np.vstack((np.fromstring(node.get('transform'),sep=' ').reshape(4,3).T,[0,0,0,1]))
def basic(z):
 d=ET.fromstring(z.read('Metadata/model_settings.config'))
 idx={int(o.get('id')):md(o)['name'] for o in d.findall('object')}
 am={idx[int(v.get('object_id'))]:mid(v) for v in d.findall('assemble/assemble_item') if not v.get('volume_id')}
 allmeta=ET.fromstring(z.read('3D/3dmodel.model'))
 assert allmeta.attrib['unit']=='millimeter'
 items=allmeta.findall('{*}build/{*}item')
 bed={idx[int(v.get('objectid'))]:mid(v) for v in items}
 assert all(v.get('printable','1')=='1' for v in items)
 paths={}
 for obj in allmeta.findall('{*}resources/{*}object'):
  name=idx[int(obj.get('id'))]
  part=obj.find('{*}components/{*}component')
  if part is None:continue
  file=next(v for k,v in part.attrib.items() if k.endswith('path')).lstrip('/')
  paths[name]=file
  bed[name]=bed[name]@mid(part)
  if name in am:am[name]=am[name]@mid(part)
 for obj in d.findall('object'):
  stat=obj.find('part/mesh_stat')
  if stat is not None:
   for k,v in stat.items():
    if k!='face_count':assert float(v)==0,(k,v)
 assert len(idx)==len(am)==len(bed)==len(paths),(len(idx),len(am),len(bed),len(paths))
 return am,bed,paths,allmeta
def mesh_from(z,file,object_id=None):
 b=z.read(file)
 if object_id is not None:
  rx=br'<object\b[^>]*\bid="'+str(object_id).encode()+br'"[^>]*>'
  st=re.search(rx,b)
  assert st is not None,(file,object_id)
  b=b[st.end():b.index(b'</object>',st.end())]
 elif b.count(b'<object ')>1:
  b=b[:b.index(b'</object>')]
 v=np.array(re.findall(br'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"',b),dtype=float)
 t=np.array(re.findall(br'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"',b),dtype=np.int32)
 m=tm.Trimesh(v,t,process=False)
 assert m.is_volume and np.isfinite(v).all(),file
 return m
def modifiers(z,cams):
 sub=ET.fromstring(z.read('Metadata/model_settings.config'))
 meta=ET.fromstring(z.read('3D/3dmodel.model'))
 table={int(obj.get('id')):obj.findall('{*}components/{*}component') for obj in meta.findall('{*}resources/{*}object')}
 allz=[]
 for obj in sub.findall('object'):
  name=md(obj)['name']
  spec=cams[name].get('zones',[])
  parts=obj.findall('part');cmps=table[int(obj.get('id'))]
  assert len(parts)==len(cmps)==len(spec)+1 and parts[0].get('subtype')=='normal_part'
  for ref,vol,cmp in zip(spec,parts[1:],cmps[1:]):
   assert vol.get('subtype')==ref['type'] and vol.get('id')==cmp.get('objectid')
   props=md(vol);assert props['name']==ref['name'],(name,ref['name'],props)
   for k,v in ref['fields'].items():assert equivalent(props.get(k),v),(name,k,props.get(k),v)
   path=next(v for k,v in cmp.attrib.items() if k.endswith('path')).lstrip('/')
   mz=mesh_from(z,path,cmp.get('objectid'))
   tz=inv(mid(cmps[0]))@mid(cmp)
   xyz=pts(tz,mz.vertices)
   corners=np.array([xyz.min(axis=0),xyz.max(axis=0)])
   ref_box=A(ref['bounds']);box=ref_box-ref_box.mean(axis=0)+ref['xyz']
   error=abs(corners-box).max()
   assert error<.001 and abs(mz.volume/np.prod(np.ptp(box,axis=0))-1.)<.0001,(name,props,corners,box)
   allz.append(dict(part=name,label=props['name'],code=ref['type'],settings=ref['fields'],box=ref_box,offset=ref['xyz'],face_count=len(mz.faces),max_deviation_mm=error))
 return allz
def check(folder,archive=FULL,output=True,titles=TITLES,counts=(84,28),dest=D5):
 cams=text_json(folder/'centers.json')
 org=zipfile.ZipFile(folder/'input.3mf','r')
 z=zipfile.ZipFile(folder/archive,'r')
 conf,p,l=settings(org)
 cfg,plates,keys=settings(z)
 aa,ab,af,ax=basic(org)
 za,zb,zf,zx=basic(z)
 app=next(v.text for v in zx.findall('{*}metadata') if v.get('name')=='Application')
 assert app.startswith('BambuStudio-')
 assert not any(k.lower().endswith('.gcode') for k in z.namelist())
 assert z.testzip() is None
 assert all(cfg.get(k)==v for k,v in conf.items())
 nmat=len(cfg['filament_colour'])
 assert cfg['filament_settings_id']==['Generic PETG']*nmat and cfg['filament_type']==['PETG']*nmat and cfg['curr_bed_type']=='Textured PEI Plate'
 if nmat==3:
  from palette import TONES
  assert cfg['filament_colour']==TONES
 mods=modifiers(z,cams)
 assert len(mods)==len(modifiers(org,cams))
 assert sorted(keys.values())==sorted(l.values())==sorted(cams)
 assert len(plates)==len(titles) and len(cams)==counts[0]
 assert all(plates[j]['name']==titles[j-1] for j in plates)
 assert len([k for k in cams if k[0]=='Q'])==counts[1]
 items={i['name']:i for d in plates.values() for i in d['items'].values()}
 n=0
 for name,v in items.items():
  c=cams[name]
  assert int(v['extruder'])==int(c.get('filament',1))
  assert v in plates[c['plate']]['items'].values(),name
  for k,u in c['config'].items():
   assert equivalent(v.get(k),u),(name,k,v.get(k),u)
   n+=1
 if output:
  d=dest/'previews';d.mkdir(exist_ok=True)
  for j in plates:
   buf=z.read('Metadata/plate_%d.png'%j)
   img=Image.open(BytesIO(buf));img.verify()
   assert min(img.size)>=200
   (d/('plate_%02d.png'%j)).write_bytes(buf)
 print('settings',len(conf),n,'plate list',[(j,len(v['items'])) for j,v in plates.items()],flush=True)
 full=[]
 for k,x in cams.items():
  i=x['plate']
  original=mesh_from(org,af[k]);current=mesh_from(z,zf[k])
  ra,rb=aa[k],ab[k]
  ca,cb=za[k],zb[k]
  ro=original.vertices;co=current.vertices
  assert len(ro)==len(co) and len(original.faces)==len(current.faces)
  def worst(x,y):
   if np.allclose(x,y,atol=.0002,rtol=0):return abs(x-y).max()
   from scipy.spatial import cKDTree
   return max(cKDTree(x).query(y)[0].max(),cKDTree(y).query(x)[0].max())
  da=worst(pts(ra,ro),pts(ca,co))
  db=worst(pts(rb,ro),pts(cb,co))
  assert max(da,db)<.001,(k,da,db)
  assert abs(current.volume/original.volume-1)<.00015
  minz=pts(cb,co)[:,2].min()
  assert abs(minz)<.0005,(k,minz)
  full.append(dict(part=k,plate=i,triangles=len(current.faces),vertices=len(co),volume_mm3=current.volume,
            watertight=current.is_watertight,bed_vertex_deviation_mm=db,assembly_vertex_deviation_mm=da,settings=items[k],min_z_mm=minz))
 summary=dict(file=archive,sha256=digest(folder/archive),application=app,project_settings_checked=len(conf),process_overrides_checked=n,
               objects=len(cams),parts=sum(k[0]!='Q' for k in cams),coupons=sum(k[0]=='Q' for k in cams),plates=len(plates),
               max_assembly_vertex_deviation_mm=max(q['assembly_vertex_deviation_mm'] for q in full),
               max_bed_vertex_deviation_mm=max(q['bed_vertex_deviation_mm'] for q in full),all_watertight=True,no_print_jobs=True)
 print('geometry audit',summary,flush=True)
 if output:
  summary.update(modifier_volumes=len(mods),colors=cfg['filament_colour'])
  save_json(dest/'checked_project.json',dict(summary=summary,objects=full,modifiers=mods))
 return summary
def diagonal_pitch(archive,plate):
 # Studio labels the user-pattern region Sparse infill even for 100%. Check
 # actual centre spacing of the two rectilinear directions on interior layers.
 with zipfile.ZipFile(archive) as z:
  text=z.read('Metadata/plate_%d.gcode'%plate).decode('utf8')
 from extrusion import WORD
 xy=np.zeros(2);obj=0;z=0.;kind='';w=.45;h=.12
 hits={};last={}
 for s in text[text.index('; CHANGE_LAYER'):].splitlines():
  if s.startswith('; MACHINE_END_GCODE_START'):break
  if s.startswith('; Z_HEIGHT:'):z=float(s[11:])
  elif s.startswith('; LAYER_HEIGHT:'):h=float(s[15:])
  elif s.startswith('; LINE_WIDTH:'):w=float(s[13:])
  elif s.startswith('; FEATURE:'):kind=s[10:].strip()
  elif s.startswith('; OBJECT_ID:'):obj=int(s[12:])
  elif s[:3] in ('G1 ','G0 '):
   v=dict(WORD.findall(s.split(';')[0]))
   old=xy;xy=np.array([float(v.get('X',xy[0])),float(v.get('Y',xy[1]))])
   if kind!='Sparse infill' or float(v.get('E',0))<=0:continue
   dx,dy=xy-old
   if abs(dx)<.26 or abs(abs(dx)-abs(dy))>.003:continue
   sign=np.sign(dx*dy)
   idx=(obj,z,sign)
   b=(xy[0]-sign*xy[1])/np.sqrt(2.)
   if idx in last:
    d=abs(b-last[idx])
    if .15<d<1.10:hits.setdefault(obj,[]).append([d,w-h*(1.-np.pi/4.)])
   last[idx]=b
 return hits
def slice_report(folder,output=True,archive=FULL,dest=D5,drive_plates=(2,8),categories=None):
 result=text_json(folder/'check-result.json')
 assert result['return_code']==0 and result['error_string']=='Success.'
 report=text_json(folder/'weights.json')
 qs=report['plates'];rows=report['parts']
 with zipfile.ZipFile(folder/archive) as z:
  cfg,plates,keys=settings(z)
  inst={q['name']:q for v in plates.values() for q in v['items'].values()}
 assert len(qs)==len(plates)==len(result['sliced_plates']) and set(rows)==set(inst)
 byplate=[];data=[]
 checks={}
 for j in drive_plates:
  checks.update(diagonal_pitch(folder/'sliced.3mf',j))
 spots={}
 def tstr(t):return '%d h %02d m'%(int(round(t/60))//60,int(round(t/60))%60)
 for i,rec in enumerate(result['sliced_plates'],1):
  assert rec['id']==i
  q=qs[str(i)]
  assert not q['notes'] and abs(q['delta_g'])<.55
  assert len(rec['filaments'])==1
  assert rec['layer_filament_change']==rec['filament_change_times']==0
  assert {int(v['extruder']) for v in plates[i]['items'].values()}=={rec['filaments'][0]['id']}
  assert len(rec['objects'])==len(plates[i]['items'])
  print('plate',i,round(q['plate_g'],2),tstr(q['time_s']),q['warnings'],flush=True)
  assert not q['warnings'],(i,q['warnings'])
  byplate.append([i,q['name'],q['objects'],round(q['net_g'],3),round(q['extra_g'],3),round(q['delta_g'],3),round(q['plate_g'],3),tstr(q['time_s']),round(q['time_s'],2),q['warnings']])
 for k,v in sorted(rows.items()):
  cf=inst[k]
  r=np.load(folder/'paths'/(k+'.npy')).astype(float)
  # Extruded bridges and support paths have a hydraulic height. Actual object
  # layer heights use Z_HEIGHT, independently reconstructed on each 3mf object.
  zp=np.unique(np.round(r[:,2]+.5*r[:,6],4))
  hz=np.diff(zp)
  assert np.isclose(zp[0],.2,atol=.00011)
  assert len(hz)>0 and np.max(abs(hz-float(cf['layer_height'])))<.0002,(k,np.unique(hz.round(4)))
  assert v['g']>0 and v['plate'] in plates
  assert cf['enable_support']=='1' or sum(v['feature_g'].get(k,0.) for k in ['Support','Support interface'])<.0001
  if cf['sparse_infill_density']=='100%':
   assert cf['sparse_infill_pattern']=='zig-zag'
   if any('sparse infill' in t.lower() for t in v['feature_g']):
    d=A(checks[v['identify_id']])
    err=abs(d[:,0]-d[:,1])
    spots[k]=dict(comparisons=len(d),median_pitch_mm=np.median(d[:,0]),nominal_pitch_mm=np.median(d[:,1]),fraction_within_10um=float(np.mean(err<.01)))
    assert np.median(err)<.008,(k,spots[k])
  printdir=cf['seam_position'] if 'seam_position' in cf else cfg['seam_position']
  data.append([k,v['plate'],round(v['g'],3),round(v['extra_g'],3),len(zp),round(zp[-1],3),cf['layer_height'],cf['wall_loops'],cf['bottom_shell_layers'],cf['top_shell_layers'],
    cf['sparse_infill_density'],cf['sparse_infill_pattern'],cf['enable_support'],cf.get('support_on_build_plate_only','0'),cf['brim_type'],cf['brim_width'],printdir,v['segments']])
 totals={}
 if categories is None:categories=[('all',range(1,12)),('production',range(3,11)),('samples',[1,2,11]),('violet',[3,5,9]),('mint',[4,6,10]),('orange',[7,8])]
 for label,keys0 in categories:
  v={m:sum(qs[str(j)][m] for j in keys0) for m in ['objects','plate_g','net_g','extra_g','delta_g','time_s']}
  v['time']=tstr(v['time_s']);totals[label]=v
 print('Totals',totals,flush=True)
 if output:
  for fn,head,vals in [('plates','index,name,parts,part_g,support_brim_g,residual_g,total_g,studio_time,seconds,warning',byplate),
                       ('parts','name,index,part_g,assigned_extras_g,layer_count,last_z,layer_height,walls,bottom_layers,top_layers,infill,pattern,support,plate_only,brim,brim_setting_mm,seam,segments',data)]:
   with (dest/(fn+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(head.split(','));w.writerows(vals)
  save_json(dest/'mass_time.json',{**report,'totals':totals,'line_pitch':spots})
  save_json(dest/'roundtrip.json',dict(save=text_json(folder/'save-result.json')['return_code'],reopen_and_slice=result['return_code'],message=result['error_string'],
     process='Bambu Studio CLI. Load authoring model > export editable 3MF > close > load 3MF > slice all plates > check saved objects, settings, transforms and deposited layers. No printer I/O.',
     project_sha256=digest(folder/archive),validation_cache_sha256=digest(folder/'sliced.3mf'),warning_count=0,all_layers_checked=True,
     times_estimated=True,physical_print=False))
 return totals
if __name__=='__main__':
 src=TMP/sys.argv[1]
 save='export' in sys.argv
 if 'slice' not in sys.argv:check(src,output=save)
 if 'model' not in sys.argv:slice_report(src,save)
 if save:
  assert all(x not in sys.argv for x in ['slice','model'])
  shutil.copyfile(src/FULL,D5/FULL)
  assert digest(src/FULL)==digest(D5/FULL)
