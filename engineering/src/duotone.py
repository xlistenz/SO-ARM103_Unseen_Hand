"""Single-spool manufacturing editions. Retain the original object XML, modifier volumes,
overrides, position within each plate and assembled pose. Translate Studio plate grid only.
No slicing instructions or device connection are saved to the release."""
from studio import *
import csv,re,shutil
from inspect_studio import check
import islands,extrusion
from reslice_full import expected
from edition import current
P=Path('05_bambu')
ROOT=P/'colors'
MAIN=os.environ.get('UH_ACTIVE_STUDIO','final_studio')
colors={
 'LP':('01_Leader_Purple','主動臂','紫','#8664CC'),
 'LG':('02_Leader_Green','主動臂','綠','#49BF8E'),
 'FO':('03_Follower_Orange','從動臂','橘','#FC913A'),
 'FR':('04_Follower_Red','從動臂','紅','#DC3942'),
 'Q':('00_Calibration','試片','試印用色','#9AABB9')}
titles=['','00A Fit','00B Drive tests','01 Leader','02 Follower','03L Base','03F Base','04 Gripper','05 Drive','06L Covers','06F Covers','00C Y tests']
def group(k):
 if k.startswith('J'):return group(k[1:])
 if k.startswith('Q'):return 'Q'
 assert k[0] in 'LF'
 from hue_map import factory
 return factory(k)
def job(code):
 isj=code.startswith('J')
 groupid=code.lstrip('J')
 base,arm,zh,hue=colors[groupid]
 folder=TMP/'UH_Hues'/code;folder.mkdir(parents=True,exist_ok=True)
 dest=ROOT/('J016' if isj else 'Trials' if code=='Q' else '')
 dest.mkdir(exist_ok=True,parents=True)
 tag='J016_' if isj else ''
 filename=tag+base+'_X1C_PETG_04_UH02H.3mf'
 archive=folder/filename
 src=TMP/('low_latch_studio' if isj else MAIN)
 # The source authoring grid contains no G-code, telemetry or remote links.
 allc=text_json(src/'centers.json')
 cs={n:v for n,v in allc.items() if group(n.split()[0])==groupid}
 if not cs:
  assert isj;return None
 old=sorted(set(v['plate'] for v in cs.values()))
 orig=len(set(v['plate'] for v in allc.values()))
 tag2=groupid+' '+base.split('_')[-1]
 labels=[tag2+' - '+(titles[p] if not isj else 'J016 '+'LFC'[p-1]+' covers') for p in old]
 byid={str(v['oid']):n for n,v in cs.items()}
 main='3D/3dmodel.model';meta='Metadata/model_settings.config';conf='Metadata/project_settings.config'
 with zipfile.ZipFile(src/'input.3mf') as z:
  h=z.read(main).decode()
  h=re.sub('(<metadata name="Title">).*?(</metadata>)',lambda m:m[1]+tag+base+' | UH02H | X1C PETG'+m[2],h)
  h=re.sub('(<metadata name="Description">).*?(</metadata>)',lambda m:m[1]+('Only if the latch test requires J016. ' if isj else 'Start with the separate calibration plates. ' if code!='Q' else 'Repeat relevant coupons for each spool. ')+'X1C 0.4 mm / Textured PEI / PETG.'+m[2],h)
  h=re.sub(r'<object id="(\d+)".*?</object>',lambda m:m[0] if m[1] in byid else '',h,flags=re.S)
  def grid(m):
   if m[1] not in byid:return ''
   c=cs[byid[m[1]]];p=c['plate'];pid=old.index(p)
   a=np.fromstring(m[2],sep=' ');assert len(a)==12
   a[9:]+=origin(pid,len(old))-origin(p-1,orig)
   assert np.max(np.abs(a[9:11]-origin(pid,len(old))[:2]-c['xy']))<.00002
   c.update(plate=pid+1,filament=1)
   return m[0].replace('transform="'+m[2]+'"','transform="'+' '.join('%.12g'%v for v in a)+'"')
  h=re.sub(r'<item objectid="(\d+)"[^>]*transform="([^"]+)"[^>]*/>',grid,h)
  assert h.count('<item objectid=')==len(cs)
  rel=XML+REL;deps=sorted(set(re.findall('p:path="/(3D/Objects/[^"]+)"',h)))
  for i,name in enumerate(deps):rel+=f'<Relationship Target="/{name}" Id="rel-{i+1}" Type="{RELTYPE}"/>\n'
  rel+='</Relationships>'
  assert len(deps)==len(cs)+sum(len(v['zones'])for v in cs.values())
  d=ET.fromstring(z.read(meta))
  for obj in d.findall('object'):
   if obj.get('id') not in byid:d.remove(obj)
   else:obj.find('metadata[@key="extruder"]').set('value','1')
  for p,pl in enumerate(d.findall('plate'),1):
   if p not in old:d.remove(pl);continue
   ix=old.index(p)
   pl.find('metadata[@key="plater_id"]').set('value',str(ix+1))
   pl.find('metadata[@key="plater_name"]').set('value',labels[ix])
   for inst in pl.findall('model_instance'):
    if inst.find('metadata[@key="object_id"]').get('value') not in byid:pl.remove(inst)
  ass=d.find('assemble')
  for x in list(ass):
   if x.get('object_id') not in byid:ass.remove(x)
  c=default_settings()
  update(c,filament_colour=hue,flush_into_support=0,wipe_tower_x=['170']*len(old),wipe_tower_y=['203']*len(old))
  o=json.loads(z.read(conf))
  for k,v in c.items():
   if k not in ('filament_colour','flush_into_support','flush_volumes_matrix','flush_volumes_vector','wipe_tower_x','wipe_tower_y'):
    assert o[k]==v or isinstance(v,list) and o[k]==v*3,(k,v,o[k])
  with zipfile.ZipFile(folder/'input.3mf','w',zipfile.ZIP_DEFLATED,compresslevel=3) as target:
   for name in deps+['_rels/.rels','[Content_Types].xml']:target.writestr(name,z.read(name))
   target.writestr('3D/_rels/3dmodel.model.rels',rel);target.writestr(main,h)
   target.writestr(meta,XML+ET.tostring(d,encoding='unicode'));target.writestr(conf,json.dumps(c,indent=2,ensure_ascii=False))
 save_json(folder/'centers.json',cs)
 stamp=[digest(Path(__file__)),digest(src/'input.3mf'),code,groupid,hue,sorted(cs)]
 report=dest/(code+'.json')
 if archive.is_file() and report.is_file() and (dest/filename).is_file():
  cached=text_json(report)
  if cached.get('stamp')==stamp and digest(archive)==digest(dest/filename)==cached['sha256']:
   print('reusing',code);return cached
 studio(folder,'input.3mf',filename,prefix='save')
 qa=dest/'audit'/code;qa.mkdir(parents=True,exist_ok=True)
 summary=check(folder,archive=filename,output=True,titles=labels,counts=(len(cs),len(cs) if code=='Q' else 0),dest=qa)
 # This second process opens only the exported 3MF in a directory with no original meshes.
 again=folder/'Open again';again.mkdir(exist_ok=True)
 shutil.copyfile(archive,again/filename)
 r=studio(again,filename,'sliced.3mf',0)
 assert r['return_code']==0 and r['plate_index']==0 and sha_match(again/filename,archive)
 assert len(r['sliced_plates'])==len(old)
 plates=[]
 with zipfile.ZipFile(again/'sliced.3mf') as z:
  assert z.testzip() is None
  for a in sorted(r['sliced_plates'],key=lambda v:v['id']):
   i=a['id'];used={n for n,b in cs.items() if b['plate']==i}
   assert {n['name'] for n in a['objects']}==used
   assert not a['warning_message'] and a['obj_cached_cnt']==a['filament_change_times']==0
   assert len(a['filaments'])==1 and a['filaments'][0]['id']==1
   raw=z.read('Metadata/plate_%d.gcode'%i)
   h=raw[:90000].decode('utf8',errors='ignore')
   fields=dict(re.findall(r'^; ([a-z0-9_]+) = (.*?)\r?$',h,re.M))
   for k,v in dict(expected,filament_colour=hue).items():assert fields.get(k)==v,(k,v,fields.get(k))
   count=int(re.search(r'; total layer number: (\d+)',h)[1])
   assert count==raw.count(b'; CHANGE_LAYER')==raw.count(b'; Z_HEIGHT:') and count>0
   assert not re.findall(rb'^T\d+',raw[raw.index(b'; CHANGE_LAYER'):raw.rindex(b'; filament end')],re.M)
   zs=list(map(float,re.findall(rb'; Z_HEIGHT: ([0-9.]+)',raw)))
   assert len(zs)==count and min(zs)==.20 and zs==sorted(zs)
   plates.append(dict(index=i,source_index=old[i-1],name=labels[i-1],codes=sorted(n.split()[0] for n in used),layers=count,max_z=zs[-1],
       mass_g=a['filaments'][0]['total_used_g'],seconds=a['total_predication'],warnings=a['warning_message'],cached=a['obj_cached_cnt'],
       changes=a['filament_change_times'],digest=hashlib.sha256(raw).hexdigest()))
   del raw
 shutil.copyfile(again/'sliced.3mf',folder/'sliced.3mf');shutil.copyfile(again/'check-result.json',folder/'check-result.json')
 weights=extrusion.audit(folder,archive='sliced.3mf',save_paths=True)
 islands.D5=qa;islands.review(folder)
 data=text_json(qa/'islands.json')
 assert len(data)==len(cs) and all(not i['floating'] and i['components']==i['anchored'] for i in data.values())
 for p in plates:
  p['components']=sum(data[k]['components']for k in p['codes'])
  p['supports']=[k for k in p['codes'] if data[k]['has_support']]
  p['net_g']=weights['plates'][p['index']]['net_g']
  p['extra_g']=weights['plates'][p['index']]['extra_g']
  p['plate_residual_g']=p['mass_g']-p['net_g']-p['extra_g']
  reference=text_json(src/'weights.json')['plates'][str(p['source_index'])]['delta_g']
  assert abs(p['plate_residual_g']-reference)<.002
 baseproj=current(P/'lids' if isj else P)
 item=dict(code=code,region=groupid,arm=arm,chinese=zh,hue=hue,project=(dest/filename).relative_to(ROOT),filename=filename,sha256=digest(archive),stamp=stamp,
  reference_sha256=digest(baseproj),check=summary,plates=plates,physical_print=False,
  mass_g=sum(v['mass_g'] for v in plates),seconds=sum(v['seconds'] for v in plates),components=sum(v['components'] for v in plates))
 shutil.copyfile(archive,dest/filename)
 save_json(report,item);print('verified',code,len(cs),len(plates),round(item['mass_g'],2),item['components'],flush=True)
 return text_json(report)
def sha_match(a,b):return digest(a)==digest(b)
def collect():
 sets={}
 for cat,prefix,codes,nn in [('standard','',('LP','LG','FO','FR'),56),('calibration','',('Q',),28),('alternates','J',('LP','LG','FO','FR'),24)]:
  target=ROOT/('J016' if prefix else 'Trials' if cat=='calibration' else '')
  group_items=[]
  for c in codes:
   if prefix and c not in {group(s.split()[0]) for s in text_json(TMP/'low_latch_studio'/'centers.json')}:continue
   x=text_json(target/(prefix+c+'.json'));x['project']=x['project'].replace('\\','/')
   assert digest(ROOT/x['project'])==x['sha256']
   group_items.append(x)
  keys=[k for item in group_items for v in item['plates']for k in v['codes']]
  assert len(set(keys))==len(keys)==nn
  sets[cat]=dict(items=group_items,parts=nn,plates=sum(len(d['plates'])for d in group_items),mass_g=sum(d['mass_g']for d in group_items),
                seconds=sum(d['seconds']for d in group_items),components=sum(d['components']for d in group_items))
  print(cat,{k:v for k,v in sets[cat].items() if k!='items'})
 save_json(ROOT/'index.json',sets)
 with (ROOT/'inventory.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow('版別,用途,配色,專案,專案盤,對應原盤,列印盤,零件,克含輔助,切片秒,層數,連續區域,有支撐零件'.split(','))
  for cat,g in sets.items():
   for r in g['items']:
    for p in r['plates']:w.writerow([cat,r['arm'],r['chinese'],r['project'],p['index'],p['source_index'],p['name'],' '.join(p['codes']),round(p['mass_g'],3),round(p['seconds']),p['layers'],p['components'],' '.join(p['supports'])])
if __name__=='__main__':
 targets=sys.argv[1:] or ['Q','LP','LG','FO','FR','JLP','JLG','JFO','JFR','collect']
 for code in targets:
  if code=='collect':collect()
  else:job(code)
