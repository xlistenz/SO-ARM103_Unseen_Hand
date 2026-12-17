"""Read-only UH02 release checks. Python standard library only. No printer or robot API.
Run: python src/verify.py [--originals PARENT] [--zip FILE]
"""
from pathlib import Path
from collections import Counter
from html.parser import HTMLParser
from urllib.parse import unquote,urlparse
from zipfile import ZipFile
import xml.etree.ElementTree as ET
import hashlib,json,csv,argparse,struct,sys,os,re
BASE=Path(__file__).resolve().parent.parent
S=BASE/'01_inputs';M=BASE/'02_mechanism';A=BASE/'03_analysis';C=BASE/'04_cad';P=BASE/'05_bambu'
MANIFEST='SHA256SUMS.txt'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def data(f):return json.loads(f.read_text('utf-8-sig'))
def rows(f):
 with f.open('r',encoding='utf-8-sig',newline='') as stream:return list(csv.DictReader(stream))
def files():
 from edition import SHORT
 for p in sorted(BASE.rglob('*')):
  if p==P/SHORT or p==C/'UH02_Follower.3mf' or (p.parent==C and p.name.startswith('UH02_') and p.suffix in ('.json','.step')):continue
  if p.is_dir() or p.suffix in ('.pyo','.pyc') or '__pycache__' in p.parts or p.name in ['.DS_Store','Thumbs.db','desktop.ini',MANIFEST]:continue
  assert p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(BASE),str(p)
  yield p
def references(originals=None):
 up=data(S/'upstream.json')
 assert len(up)==42 and len(set(q['filename'] for q in up))==42
 for q in up:
  p=BASE/q['filename']
  assert p.resolve().is_relative_to(S) and sha(p)==q['sha256'],q['filename']
  assert q['source'].startswith('https://raw.githubusercontent.com/')
 old=data(S/'source_inventory.json')['檔案']
 assert len(old)==17 and all(len(v['SHA256'])==64 for v in old)
 if originals is not None:
  for v in old:
   p=originals/v['檔案']
   assert p.resolve().is_relative_to(originals.resolve()) and sha(p)==v['SHA256'],p
 return dict(upstream_files=len(up),originals_checked=len(old) if originals else None)
def physical():
 bom=rows(S/'BOM.csv')
 need={r['代碼']:int(r['總需求']) for r in bom}
 assert len(need)==17
 for k,n in {'C001':1,'C044':2,'C046':3,'C018':6,'BUS':12,'H':12,'I':8,'Bar':2,'MF106':2,'M3':90,'PA2':60,'Clamp':4}.items():
  assert need[k]==n,k
 for r in bom:assert int(r['主動臂 L'])+int(r['從動臂 F'])==need[r['代碼']]
 screws={v['id']:v for v in rows(M/'screws.csv')}
 assert len(screws)==150 and all(float(v['length_mm'])==6 for v in screws.values())
 seen=[]
 for r in rows(S/'Fasteners.csv'):
  ids=r['對照 screws.csv 鎖點'].split(' / ')
  assert len(ids)==int(r['顆數'])
  seen.extend(ids)
  for k in ids:
   q=screws[k]
   for j,h in [('arm','臂'),('type','螺絲'),('through','穿過零件'),('application','用途')]:assert q[j]==r[h],k
 assert sorted(seen)==sorted(screws)
 for arm,n1,n2 in [('F',44,31),('L',46,29)]:
  assert Counter(q['type'] for q in screws.values() if q['arm']==arm)=={'M3':n1,'PA2':n2}
 leads=rows(S/'BUS_lengths.csv')
 assert {r['代碼'] for r in leads}=={a+h for a in 'LF' for h in ('01','12','23','34','45','56')}
 assert len(leads)==12
 printed=rows(S/'Printed.csv')
 r0=[r for r in rows(P/'parts.csv') if 3<=int(r['index'])<=10]
 assert len(printed)==len(r0)==56
 assert Counter(v['name'][0] for v in r0)=={'L':20,'F':36}
 assert {(r['代碼與名稱'],r['實體盤'],r['淨件 g']) for r in printed}=={(r['name'],r['index'],r['part_g']) for r in r0}
 return dict(purchased_categories=len(need),printed_positions=len(printed),fasteners=len(seen),BUS=len(leads))
def neutral():
 summaries={}
 for name,n in [('Leader',125),('Follower',146),('ParallelTool',35)]:
  base='UH02H_'+name
  z=data(C/(base+'_check.json'))['summary']
  assert z['sha256']==sha(C/(base+'.step')) and z['read_count']==z['unique_names']==z['expected_count']==n
  assert not (z['missing'] or z['failed_validity'] or z['changed_solids'])
  summaries[name]=n
  if name!='ParallelTool':
   d=data(C/'wiring'/(name[0]+'_wiring.json'))
   assert d['shape_sha256']==sha(C/'wiring'/('UH02_'+name+'_wiring.step'))
   assert len(d['cables'])==(6 if name=='Leader' else 7)
 specs=data(C/'validation_parts.json')
 assert len(specs)==84
 for r in specs:
  assert r['STEP_valid'] and r['stl_volume_ok'] and not r['stl_self_hits'] and r['STEP_relative_error']<.00002
  for ext in ['step','stl']:
   assert sha(BASE/r[ext])==r['sha256_'+ext],r[ext]
  with (BASE/r['stl']).open('rb') as f:
   f.seek(80);count=struct.unpack('<I',f.read(4))[0]
   assert count==r['stl_triangles'] and f.seek(0,2)==84+50*count
 assert {r['id'] for r in specs}=={r['name'].split(' - ')[0] for r in rows(P/'parts.csv')}
 return summaries
def studio(folder,number,plates,settings):
 from edition import current
 archive=current(folder)
 sig=sha(archive)
 rec=data(folder/'roundtrip.json')
 assert sig==rec['project_sha256'] and rec['save']==rec['reopen_and_slice']==rec['warning_count']==0
 assert rec['all_layers_checked'] and not rec['physical_print']
 check=data(folder/'checked_project.json');c=check['summary']
 assert c['sha256']==sig and c['objects']==number and c['plates']==plates and c['all_watertight']
 assert c['project_settings_checked']==580 and c['process_overrides_checked']==settings
 assert all(r['watertight'] and r['bed_vertex_deviation_mm']<1.e-4 and r['assembly_vertex_deviation_mm']<1.e-4 for r in check['objects'])
 cfg=data(folder/'saved_parameters.json');assert sig==cfg['sha256']
 with ZipFile(archive) as z:
  assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
  assert not any(n.lower().endswith(('.gcode','.bgcode')) for n in z.namelist())
  model=ET.fromstring(z.read('3D/3dmodel.model'))
  assert model.attrib['unit']=='millimeter' and len(model.find('{*}build'))==number
  assert len([p for p in z.namelist() if p.lower().startswith('3d/objects/') and p.endswith('.model')])==number
  pref=json.loads(z.read('Metadata/project_settings.config'))
  assert pref==cfg['project'] and len(pref)==583
  for k,value in [('printer_settings_id','Bambu Lab X1 Carbon 0.4 nozzle'),('curr_bed_type','Textured PEI Plate'),
    ('filament_type',['PETG']),('filament_settings_id',['Generic PETG']),('nozzle_diameter',['0.4']),
    ('nozzle_temperature',['255']),('textured_plate_temp',['70']),('filament_max_volumetric_speed',['10']),('filament_flow_ratio',['0.95'])]:
   if (number==84 or folder.name=='lids') and isinstance(value,list) and k!='nozzle_diameter':value=value*3
   assert pref[k]==value,k
  config=ET.fromstring(z.read('Metadata/model_settings.config'))
  assert len(config.findall('plate'))==plates
  records={}
  for obj in config.findall('object'):
   m={t.get('key'):t.get('value') for t in obj.findall('metadata')}
   label=m['name']
   records[label]={k:v for k,v in m.items() if k in pref and k not in ('extruder','name','face_count')}
   assert label and int(m['extruder'])==cfg['material_slot'][label]
   mod=[{t.get('key'):t.get('value') for t in part.findall('metadata')} for part in obj.findall('part') if part.get('subtype')=='modifier_part']
   assert mod==cfg['local_modifiers'][label]
  assert sum(len(z) for z in cfg['local_modifiers'].values())==c['modifier_volumes']
  if folder.name=='lids':
   assert pref['filament_colour']==['#9274CD','#51C7A6','#FA974F'] and c['modifier_volumes']==0
   assert all(cfg['material_slot'][t['part']]==int(t['plate']) for t in check['objects'])
  if number==84:
   assert pref['filament_colour']==['#9274CD','#51C7A6','#FA974F'] and c['modifier_volumes']==10
   assert all(z['max_deviation_mm']<.001 for z in check['modifiers'])
   assert all(cfg['material_slot'][t['part']]==[3,3,1,2,1,2,3,3,1,2,2][int(t['plate'])-1] for t in check['objects'])
  assert records==cfg['per_object_overrides'] and len(records)==number
  assert sum(map(len,records.values()))==settings
  assert all('Metadata/plate_%d.png'%i in z.namelist() for i in range(1,plates+1))
 ps=rows(folder/'parts.csv');pr=rows(folder/'process_by_part.csv');tt=rows(folder/'plates.csv')
 assert len(ps)==len(pr)==len(check['objects'])==number and len(tt)==plates
 assert {p['name'] for p in ps}==set(records)=={p['part'] for p in check['objects']}
 for p in tt:
  assert not p['warning'] and float(p['total_g'])>0 and float(p['seconds'])>0
  assert sum(r['index']==p['index'] for r in ps)==int(p['parts'])
 lc=rows(folder/'layer_checks.csv')
 assert len(lc)==number and all(int(v['disconnected'])==0 and int(v['layer_components'])==int(v['touch_below_or_support']) for v in lc)
 return dict(filename=archive.name,sha256=sig,objects=number,plates=plates,settings=len(pref),object_overrides=settings,
   layer_components=sum(int(t['layer_components']) for t in lc),warnings=0)
def results():
 raw=data(A/'reach/trial_torque.json')
 assert len(raw)==9
 base=sum(data(A/'reach'/(k+'_clearance.json'))['rows'] for k in raw)
 assert base==7239
 blocks=data(A/'blocks/report.json')
 assert blocks['project_sha256']==data(P/'blocks/roundtrip.json')['project_sha256']
 assert len(blocks['cases'])==3
 blocks_frames=sum(data(A/'blocks'/(k+'_clearance.json'))['rows'] for k in blocks['cases'])
 assert blocks_frames==2073
 flat=data(A/'flat/report.json')['cases']
 assert set(flat)=={'B1','B2','ref'}
 for k,d in flat.items():
  assert d['nominal']['peak_Nm']<d['reference_high_Nm'] and d['cam_and_heavy_Nm']<.980665 and d['flex']['min_underside_mm_at_yaw']['0.5']>0
 for a in 'FL':
  c=data(A/'flat'/('corner_'+a+'.json'))
  assert c['tests']==297 and min(c['min_by_test'].values())>0
 dense=sum(data(A/'flat/dense'/(k+'_clearance.json'))['rows'] for k in ('flat_160','flat_block'))
 assert dense==5522
 ab=data(A/'reach/mass_basis.json')
 assert len(ab['scenarios'])==10 and [len(g['scenarios']) for g in ab['blocks'].values()]==[4,4]
 assert len(rows(A/'pareto_3mm.csv'))==4
 assert len(list((A/'fea').glob('*_print.json')))==16 and len(list((A/'volume').glob('*.npz')))==16
 assert len(list((M/'routes/bank').glob('*.npz')))==30
 return dict(benchmark_frames=base,desktop_block_frames=blocks_frames,flat_frames_100Hz=dense,flat_cases=len(flat))
def production(studio):
 groups=dict(zip(['main','tools','options','blocks','bench','lids'],studio,strict=True))
 pack=data(C/'production_parts.json')
 assert pack['objects']==len(pack['items'])==143
 assert Counter(q['project'] for q in pack['items'])=={k:g['objects'] for k,g in groups.items()}
 assert len({q['stl'] for q in pack['items']})==len({q['step'] for q in pack['items']})==143
 for k,g in groups.items():
  subset=[q for q in pack['items'] if q['project']==k]
  assert {q['part'] for q in subset}=={r['name'] for r in rows((P if k=='main' else P/k)/'parts.csv')}
  assert all(q['project_sha256']==g['sha256'] for q in subset)
 for q in pack['items']:
  for ext in ['stl','step']:
   path=(BASE/q[ext]).resolve()
   assert path.is_relative_to(C) and path.suffix.lower()=='.'+ext and sha(path)==q[ext+'_sha256'],path
   assert q[ext+'_solids']==1
  assert abs(q['base_mm'])<.0001
  assert q['bidir_nearest_vertices_mm']<.0001 and q['bidir_nearest_centroids_mm']<.0001
  assert q['stl_studio_relative_volume_error']<1.e-5 and q['step_stl_relative_volume_error']<.002
 build=data(C/'production_rebuild.json')
 steps={t['job']:t['exit'] for t in build['tasks']}
 assert build['passed'] and len(steps)==24 and not any(steps.values())
 assert set(build['groups'])==set(groups)
 for k,g in build['groups'].items():
  assert groups[k]==g['release'] and g['identical_build_and_component_transforms'] and g['identical_583_settings_and_per_part_options']
  assert g['identical_object_files']+len(g['other_tessellations'])==groups[k]['objects']
  for alt in g['other_tessellations'].values():
   assert max(alt[way]['max_mm'] for way in ('forward','reverse'))<.03
 return dict(paired_STEP_STL=pack['objects'],rebuild_tasks=len(build['tasks']),matching_layout_and_settings=len(groups),max_errors=pack['maximum'])
def reslice_report(studio):
 a=data(P/'reslice_check.json')
 assert not a['physical_print'] and a['non_ascii_path'] and a['spaces_in_path']
 release={g['sha256']:g for g in studio}
 assert len(a['projects'])==6 and {q['source_sha256'] for q in a['projects']}==set(release)
 assert a['settings']['filament_type']=='PETG' and a['settings']['curr_bed_type']=='Textured PEI Plate'
 assert a['settings']['printer_settings_id']=='Bambu Lab X1 Carbon 0.4 nozzle'
 assert [a['settings'][k] for k in ('nozzle_temperature','textured_plate_temp','filament_flow_ratio','filament_max_volumetric_speed')]==['255','70','0.95','10']
 allp=[]
 for group in a['projects']:
  meta=release[group['source_sha256']]
  d=P if group['group']=='main' else P/group['group']
  ps=group['plates']
  assert len(ps)==meta['plates'] and sum(q['objects'] for q in ps)==meta['objects']
  old=data(d/'mass_time.json')['plates']
  for q in ps:
   assert q['version']=='02.08.02.61' and q['cached_objects']==q['filament_changes']==0 and not q['warnings']
   assert q['settings_reconfirmed'] and len(q['script_sha256'])==64 and q['layers']>=q['max_object_layers']>0
   prev=old[q['plate']]
   assert prev['objects']==q['objects'] and prev['name']==q['name']
   assert abs(prev['plate_g']+q['delta_g']-q['mass_g'])<.00001
  allp.extend(ps)
 assert len(allp)==a['plates']==32 and sum(q['layers'] for q in allp)==a['layers'] and a['objects']==143
 assert max(abs(q['delta_g']) for q in allp)==a['max_delta_g']<.05
 assert max(abs(q['delta_seconds']) for q in allp)==a['max_delta_seconds']<10
 return {k:a[k] for k in ['plates','objects','layers','max_delta_seconds','max_delta_g','non_ascii_path','spaces_in_path','physical_print']}
def supplemental():
 d=data(A/'volume/repeatability.json')
 assert d['passed'] and len(d['fields'])==16 and d['max_relative_sensitivity_error']<5.e-6
 for field in d['fields'].values():
  assert field['history_except_walltime_identical'] and field['max_abs_density_error']==0 and field['max_abs_design_error']==0
  assert field['original_iterations']==field['repeat_iterations'] and all(field['identical_input_arrays'].values())
 iters=sum(x['original_iterations'] for x in d['fields'].values())
 assert iters==2234
 base=A/'grip/sharing'
 samples={n:len(rows(base/(n+'.csv'))) for n in ['close_0.27','close_0.34','open_0.27']}
 assert all(v==5373 for v in samples.values())
 variants=data(base/'pin_comparison.json')
 assert variants['gears']=={'F61':2.25,'VE':2.10,'VF':2.35}
 assert len(variants['checks'])==9 and variants['validated_CSV_rows']==48357
 assert set(q['key'] for q in variants['checks'])=={id+n for id in ('','VE_','VF_') for n in samples}
 steps={u['code']:u['step_sha256'] for u in data(C/'production_parts.json')['items']}
 for q in variants['checks']:
  k=q['key'];short=k.split('_',1)[0]
  assert q['json_sha256']==sha(base/(k+'.json')) and q['csv_sha256']==sha(base/(k+'.csv'))
  assert q['residual']<1.e-6 and q['rows']==5373
  assert steps[short if short in ('VE','VF') else 'F61']==q['step_sha256']
 assert len(variants['steps'])==12 and set(variants['cases'])=={'ref','B1','B2'}
 for name,values in variants['variants'].items():
  assert set(values)==set(samples)
  for mode,loads in values.items():
   assert set(loads)==set(variants['cases'])
   for loads1 in loads.values():
    assert [r['gap_um'] for r in loads1]==variants['steps']
    assert all(abs(sum(a['worst_shares'])-1)<1e-8 and a['factor']>0 for a in loads1)
 d=data(base/'witness.json')
 assert d['sha256']==data(P/'bench/roundtrip.json')['project_sha256']
 assert d['blocks_sha256']==data(P/'blocks/roundtrip.json')['project_sha256']
 return dict(SIMP_repeated_fields=16,SIMP_repeated_iterations=iters,contact_scenarios_per_pinion=samples,pinion_CSV_samples=variants['validated_CSV_rows'])
def kinematics():
 loc=C/'kinematics';d=data(loc/'verification.json')
 objs=set()
 for arm,number in [('L',125),('F',146)]:
  index=data(loc/(arm+'_map.json')); report=d['models'][arm]
  assert report['urdf']==index['urdf'] and report['parts']==len(index['parts'])==number
  root=loc/index['urdf']
  assert root.resolve().is_relative_to(loc) and sha(root)==index['sha256']
  model=ET.parse(root).getroot()
  assert set(x.attrib['filename'] for x in model.iter('mesh'))=={x['file'] for x in index['meshes'].values()}
  assert len(index['meshes'])==report['visual_files']
  assert sorted(index['parts'])==sorted(n for m in index['meshes'].values() for n in m['members'])
  for item in index['meshes'].values():
   path=(loc/item['file']).resolve()
   assert path.is_relative_to(loc/'meshes') and sha(path)==item['sha256'],path
   objs.add(path)
 assert len(objs)==87 and len(d['cases'])==10
 assert d['total_pose_pairs']==sum(q['frames'] for q in d['cases'].values())==31690
 maxima={k:max(q[k] for q in d['cases'].values()) for k in ('max_streamed_width_mm','width_mm','tip_vs_trace_mm','jaw_center_mm','trigger_origin_mm')}
 assert max(maxima.values())<.00001
 return dict(urdf_models=2,visual_meshes=len(objs),pose_pairs=d['total_pose_pairs'],max_errors=maxima)
class Links(HTMLParser):
 def __init__(self,base):super().__init__();self.base=base;self.links=set()
 def handle_starttag(self,tag,attrs):
  facts=dict(attrs)
  if tag in ('script','img','iframe','link','source'):assert not (facts.get('src') or facts.get('href') or '').startswith(('https:','http:'))
  if tag=='a' and 'href' in facts:
   p=urlparse(facts['href'])
   if p.scheme=='https' or not p.path:return
   assert not p.scheme
   to=(self.base/unquote(p.path)).resolve()
   assert to.is_relative_to(BASE) and to.exists(),to
   self.links.add(str(to))
def documents():
 links=0
 for name in ['START.html','Fit_Check.html','UnseenHand.html','Engineering.html','Service.html','06_design/Topology.html','06_design/Studio.html','Supports.html','Colors.html','06_design/conceal/index.html','06_design/conceal/paths.html','04_cad/comparison/index.html']:
  soup=Links((BASE/name).parent)
  html=(BASE/name).read_text(encoding='utf8')
  soup.feed(html);soup.close();links+=len(soup.links)
  assert '@@PAYLOAD@@' not in html and '/*DATA*/{}' not in html
  if name=='Fit_Check.html':
   assert data(P/'roundtrip.json')['project_sha256'] in html
   assert json.dumps(data(A/'grip/sharing/pin_comparison.json'),ensure_ascii=False,separators=(',',':')) in html
 mdlinks=0
 for path in (BASE/'STATUS.md',BASE/'NOTICE.md',BASE/'src/README.md',C/'kinematics/README.md'):
  for url in re.findall(r'\]\(([^)]+)\)',path.read_text('utf8')):
   u=urlparse(url.strip('<>'))
   if u.scheme in ('https','http') or not u.path:continue
   ref=(path.parent/unquote(u.path)).resolve()
   assert not u.scheme and ref.is_relative_to(BASE) and ref.exists(),ref
   mdlinks+=1
 specs=data(C/'sections/pdf_verification.json')
 assert len(specs)==3 and specs[0]['internal_destinations']>=100 and len(specs[1]['scale_checks'])==11
 assert [p['pages'] for p in specs]==[len(data(C/'sections/guide_pages.json')),11,24]
 spec=data(C/'sections/parts_check.json')
 assert len(spec['printed_parts'])==143 and len(spec['screw_markers'])==150
 assert {r['id'] for r in spec['screw_markers']}=={v['id'] for v in rows(M/'screws.csv')}
 assert {r['code']:r['source_sha256'] for r in spec['printed_parts']}=={q['code']:q['stl_sha256'] for q in data(C/'production_parts.json')['items']}
 assert len(specs[2]['part_checks'])==143 and specs[2]['screw_locations']==150 and specs[2]['internal_destinations']==46
 assert specs[2]['max_bounds_error_mm']<.0001 and specs[2]['max_relative_area_difference']<.0001
 start=(BASE/'START.html').read_text('utf8')
 assert all(s['file'] in start for s in specs)
 for s in specs:assert sha(BASE/s['file'])==s['sha256']
 return dict(local_html_links=links,local_document_links=mdlinks,pdf_page_counts=[v['pages'] for v in specs],printed_part_outlines=len(specs[2]['part_checks']))
def check(originals=None):
 out=dict(references=references(originals),BOM=physical(),CAD=neutral(),studio=[],tests=results(),documents=documents())
 for child,n,plates,setting in [('',84,11,1437),('tools',4,2,56),('options',24,12,448),('blocks',2,2,28),('bench',5,2,71),('lids',24,3,504)]:
  out['studio'].append(studio(P/child,n,plates,setting))
 assert sum(k.suffix=='.3mf' for k in files())==13
 out.update(manufacturing=production(out['studio']),verification=supplemental(),kinematics=kinematics())
 out['separate_studio_check']=reslice_report(out['studio'])
 import extended_qa as x,extra_checks as y,release_checks as rj
 v=sys.modules[__name__]
 out.update(visibility=x.opt(v),face_transfer=x.drive(v),wire_sweep=x.cabling(v),clips=x.springs(v),cable_motion=y.frames(v),support_inspection=y.support(v),two_tone=y.hues(v),final_edition=rj.check(v))
 out['totals']={q:sum(rec[q] for rec in out['studio']) for q in ['objects','plates','object_overrides','warnings','layer_components']}
 return out
def compare_manifest(zip_path=None):
 info=(BASE/MANIFEST).read_text('utf8').splitlines()
 known={line[66:]:line[:64] for line in info}
 assert len(known)==len(info) and len(known)>900
 for key,val in known.items():
  q=(BASE/key).resolve()
  assert q.is_relative_to(BASE) and q.is_file() and sha(q)==val,key
 print('SHA-256 files verified',len(known))
 if zip_path:
  with ZipFile(zip_path) as z:
   assert z.testzip() is None
   assert len(z.namelist())==len(known)+1
   assert z.read('v02/'+MANIFEST)==(BASE/MANIFEST).read_bytes()
   for key,val in known.items():assert hashlib.sha256(z.read('v02/'+key)).hexdigest()==val,key
  print('ZIP verified',sha(zip_path))
if __name__=='__main__':
 if not __debug__:raise SystemExit('Run without -O. Checks use Python assertions.')
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--zip',type=Path);p.add_argument('--originals',type=Path,default=os.environ.get('UH_REFERENCE_ROOT'))
 opt=p.parse_args()
 print(json.dumps(check(opt.originals),indent=2))
 compare_manifest(opt.zip)
