"""Standard-library crosschecks of the release views, sweep samples and J split projects."""
from collections import Counter
from math import isclose
def frames(v):
 root=v.M/'routes/independent/paths';out={}
 for arm in 'FL':
  rec=v.data(root/(arm+'.json'))
  assert len(rec['cases'])==14 and rec['all_clear'] and rec['hz']==100
  counts=segments=0;g=3.;pair=3.;extra=6.
  for key,values in rec['cases'].items():
   assert values['case']==key and values['arm']==arm and values['clear']
   file=root/(arm+'_'+key+'.csv')
   assert v.sha(file)==values['sha256']
   rows=v.rows(file);counts+=len(rows)
   assert len(rows)==values['all']['count']==values['frames']==sum(r['count']for r in values['stages'].values())
   assert values['loaded']['count']==sum(int(t['loaded'])for t in rows)
   assert all(i==int(d['frame']) and abs(float(d['t_sec'])-.01*i)<.00001 for i,d in enumerate(rows))
   n=sum(int(t['segments'])for t in rows);segments+=n
   assert n==values['segments']
   for k,f in [('body','wire_body_mm'),('cross','wire_pair_mm'),('extra','external_mm')]:
    if arm=='L' and k=='extra':continue
    val=min(float(t[f]) for t in rows)
    assert val>0 and isclose(val,values['all'][k][0],abs_tol=1e-7)
    assert int(values['all'][k][-1])==min(range(len(rows)),key=lambda i:float(rows[i][f]))
    if k=='body':g=min(g,val)
    if k=='cross':pair=min(pair,val)
    if k=='extra':extra=min(extra,val)
  assert counts==rec['frames']==42734 and segments==rec['segments']
  out[arm]=dict(cases=14,frames=counts,segments=segments,min_body_mm=g,pair_or_cap_mm=pair,external_or_cap_mm=extra if arm=='F' else None)
 return out
def support(v):
 folder=v.P/'support'
 full=v.data(folder/'all_projects.json');table=v.rows(folder/'all_projects.csv')
 finer=v.data(folder/'extra_0.28.json')
 sets={q:v.data(v.P/(q if q!='main' else '')/'roundtrip.json')for q in ['main','options','lids','tools','bench','blocks']}
 groups={q:v.data(v.P/(q if q!='main' else '')/'islands.json')for q in sets}
 parts={r['code']:r for r in v.data(v.C/'production_parts.json')['items']}
 assert len(full)==len(table)==143 and set(full)==set(parts)=={m['part']for m in table}
 assert set(finer)=={'F02','L02','F20','L50','L51','F30'}
 scripts=[v.sha(v.BASE/'src'/name)for name in ('egress.py','peel.py')]
 for d,step in [(full,.42),(finer,.28)]:
  for k,u in d.items():
   q=u['project'];x=sets[q];f=parts[k]
   assert u['key']==k and u['part']==f['part'] and f['project']==q
   assert u['source']==[f['stl_sha256'],x['project_sha256'],x['validation_cache_sha256'],*scripts]
   assert u['has_support']==groups[q][k]['has_support']==bool(u['profile'])
   if not u['profile']:continue
   p=u['profile']
   assert p['exterior']['clear_fraction']==1 and p['pitch_mm']==step and p['segments']==sum(u['path_count'].values())
   assert 0<=p['flex_1.68']['clear_fraction']<=1 and 0<=p['axis_1.68']['clear_fraction']<=1
   assert p['flex_1.68']['clear_fraction']+1e-7>=p['axis_1.68']['clear_fraction']
   assert p['flex_1.68']['clear_fraction']+1e-7>=p['flex_3.0']['clear_fraction']
   assert set(u['samples'])=={'bent','axis'}
 n=[u['profile'] for u in full.values()if u['has_support']]
 assert len(n)==90
 return dict(objects=len(full),with_support=len(n),segments=sum(x['segments']for x in n),samples=sum(x['supports_sampled']for x in n),finer=sorted(finer))
def hues(v):
 from hue_map import factory,choice
 assert choice=={'L':'J','F':'J'}
 folder=v.P/'colors';ix=v.data(folder/'index.json')
 assert len(list(folder.rglob('*.3mf')))==7
 ref=v.data(v.P/'checked_project.json');refs=v.data(v.P/'lids/checked_project.json')
 groups=[('standard',ref,56,4),('calibration',ref,28,1),('alternates',refs,24,2)]
 count=Counter();info={};result={};seen=set()
 colors={'LP':'#8664CC','LG':'#49BF8E','FO':'#FC913A','FR':'#DC3942','Q':'#9AABB9'}
 for cat,base,size,number in groups:
  a=ix[cat]
  assert a['parts']==size and len(a['items'])==number
  records={row['part']:row for row in base['objects']}
  mod=Counter(r['part']for r in base['modifiers'])
  names=[];plates=[]
  for e in a['items']:
   code=e['code'];proj=folder/e['project'];name=e['region']
   single=v.data(proj.parent/(code+'.json'));single['project']=single['project'].replace('\\','/')
   assert single==e
   assert e['reference_sha256']==base['summary']['sha256']
   assert v.sha(proj)==e['sha256']==e['check']['sha256']
   assert not e['physical_print']
   audit=proj.parent/'audit'/code
   reports=v.data(audit/'checked_project.json');qa=v.data(audit/'islands.json')
   assert reports['summary']==e['check']
   assert e['check']['colors']==[colors[name]]==[e['hue']]
   assert e['check']['max_bed_vertex_deviation_mm']<.001 and e['check']['max_assembly_vertex_deviation_mm']<.001
   assert e['check']['plates']==len(e['plates'])
   with v.ZipFile(proj) as z:
    assert not z.testzip() and not any(k.endswith('.gcode') for k in z.namelist())
    c=v.json.loads(z.read('Metadata/project_settings.config'))
    assert c['filament_colour']==[e['hue']] and c['filament_settings_id']==['Generic PETG'] and c['filament_type']==['PETG']
    assert c['printer_model']=='Bambu Lab X1 Carbon' and c['printer_variant']=='0.4' and c['curr_bed_type']=='Textured PEI Plate'
    assert c['nozzle_temperature']==['255'] and c['textured_plate_temp']==['70'] and c['filament_max_volumetric_speed']==['10']
    b=v.ET.fromstring(z.read('Metadata/model_settings.config'))
    def md(o):return {m.get('key'):m.get('value')for m in o.findall('metadata') if m.get('key')}
    assembled={o.get('id'):md(o)['name']for o in b.findall('object')}
    assert len(assembled)==len(qa)==e['check']['objects']
    actual={md(o)['name']:md(o) for o in b.findall('object')}
    assert len(b.findall('plate'))==len(e['plates'])
    for p,meta in zip(e['plates'],b.findall('plate')):
     plates.append(p)
     assert not p['warnings'] and p['changes']==p['cached']==0 and p['layers']>0 and abs(p['plate_residual_g']-.33514)<.002
     objects=[assembled[md(node)['object_id']]for node in meta.findall('model_instance')]
     assert sorted(s.split()[0] for s in objects)==p['codes'] and md(meta)['plater_name']==p['name']
     assert all(records[s]['plate']==p['source_index'] for s in objects)
    for obj in reports['objects']:
     part=obj['part'];token=part.split()[0]
     x=records[part];q=qa[token]
     assert token not in seen and q['anchored']==q['components'] and not q['floating']
     seen.add(token);names.append(part)
     assert obj['triangles']==x['triangles'] and obj['vertices']==x['vertices'] and obj['watertight']
     assert isclose(obj['volume_mm3'],x['volume_mm3'],rel_tol=2e-6)
     origin=x['settings'];same=obj['settings']
     assert actual[part]['extruder']==same['extruder']=='1'
     assert all(same.get(k)==u and actual[part].get(k)==u for k,u in origin.items() if k not in ('extruder','identify_id','object_id','instance_id')),(code,part,set(origin.items())-set(same.items()))
     assert name==('Q' if token.startswith('Q') else factory(token.lstrip('J')))
    assert len(reports['modifiers'])==sum(mod[n]for n in actual)
   assert sum(q['components']for q in qa.values())==e['components']
   for p in e['plates']:count[code]+=len(p['codes'])
   info[code]=dict(mass_g=e['mass_g'],plates=len(e['plates']),parts=count[code],seconds=e['seconds'],colour=e['hue'])
  assert len(set(names))==size==len(names)
  assert len(plates)==a['plates']
  for m in ['seconds','mass_g','components']:assert isclose(sum(p[m]for p in plates),a[m],abs_tol=.0001)
  result[cat]={k:x for k,x in a.items() if k!='items'}
 assert len(seen)==108
 ret=v.data(folder/'reslice_colors.json')
 rc=ret['summary'];z=ret['height_check']
 assert rc['files']==7 and rc['plates']==16 and rc['objects']==108 and not rc['physical_print']
 assert rc['spaces'] and rc['non_ascii_path']
 assert rc['worst_delta_g']<.05 and rc['worst_delta_s']<20.
 assert z['identical_object_schedules']==108 and not z['changed_object_schedules']
 live=Counter();heights=set();global_changes=0
 for x in [r for g in ix.values()for r in g['items']]:
  code=x['code'];r=ret['projects'][code]
  assert r['sha256']==x['sha256'] and r['file']==x['filename']
  assert len(r['plates'])==len(z['first'][code])==len(x['plates'])
  for p,a,b in zip(r['plates'],z['first'][code],x['plates']):
   assert p['plate']==a['plate']==b['index'] and p['first_pass_layers']==a['plate_changes']==b['layers']
   assert p['items']==b['codes']==sorted(a['model_layers'])
   assert p['hue']==x['hue'] and not p['warnings'] and not p['cached'] and not p['changes']
   assert p['height_counts']==a['model_layers'] and p['height_digests']==a['schedule_sha256']
   assert isclose(p['delta_g'],p['mass_g']-b['mass_g'],abs_tol=1e-6)
   assert isclose(p['delta_s'],p['seconds']-b['seconds'],abs_tol=1e-6)
   global_changes+=p['layers'];heights.update(p['items']);live[code]+=len(p['items'])
 assert live==count and heights==seen and global_changes==rc['layers']
 cad=v.data(v.C/'assembly_hues.json')
 for role,items in cad['checks'].items():
  assert items['sha256']==v.sha(v.C/('UH02H_'+role+'.step'))
  parts=v.data(v.C/('UH02H_'+role+'.json'))['items'].values()
  assert Counter(p['tone'] for p in parts if p['group']=='PETG')==items['regions']
  assert all(p['tone']==factory(p['id']) for p in parts if p['group']=='PETG')
  if role=='ParallelTool':continue
  arm=v.data(v.C/'kinematics'/(role[0]+'_map.json'))
  assert all(arm['parts'][p['id']]['color']==p['tone'] for p in parts if p['group']=='PETG')
 return dict(palette='J',projects=info,totals=result,independent=rc,same_object_heights=len(heights),different_plate_heights=z['changed_plate_schedules'])
