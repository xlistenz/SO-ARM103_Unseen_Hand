"""Read-only cross-checks for J plate supports, masses and torque results. Standard library."""
from collections import Counter
from math import isclose,isfinite
def check(v):
 root=v.P/'colors';idx=v.data(root/'index.json')
 sup=v.data(root/'support/release.json');baseline=v.data(v.P/'support/all_projects.json')
 records=v.rows(root/'support/release.csv')
 assert len(records)==len(sup)==143 and set(sup)==set(baseline)=={r['part']for r in records}
 names={};expected={};codes={}
 for cat in idx.values():
  for e in cat['items']:
   names[e['code']]=e['sha256']
   for p in e['plates']:
    for k in p['codes']:
     assert k not in expected
     expected[k]=(e['code'],p['index'],e['sha256'],k in p['supports'])
     codes[k]=e['filename']
 tracks=Counter()
 for key,d in sup.items():
  assert d['source'][0]==baseline[key]['source'][0]
  assert d['part']==baseline[key]['part']
  if key in expected:
   assert expected[key]==(d['project'],d['plate'],d['source'][1],d['has_support'])
   assert d['source'][3:]==baseline[key]['source'][3:]
  else:assert d==baseline[key] and d['project']in ['bench','blocks','tools','options']
  s=d['profile'];tracks['objects']+=1
  if not s:continue
  assert d['has_support'] and s['pitch_mm']==.42 and s['exterior']['clear_fraction']==1.0
  assert sum(d['path_count'].values())==s['segments'] and s['flex_1.68']['clear_fraction']>=.99
  tracks['with_support']+=1;tracks['samples']+=s['supports_sampled'];tracks['segments']+=s['segments']
 assert len(expected)==108 and tracks['with_support']==90
 folder=v.A/'colours';w=v.data(folder/'reconciliation.json');poses=v.rows(folder/'torque.csv')
 parts=v.rows(folder/'print_mass.csv')
 assert w['files']=={k:q for k,q in names.items() if k!='Q'} and len(parts)==56==len(set(k['id'] for k in parts))
 assert all(codes[k['id']]==k['standard_file'] for k in parts)
 for a in 'LF':
  rows=[x for x in parts if x['id'][0]==a]
  for suffix,version,field in [('standard','standard','colour_g'),('all_optional','all_optional','with_alternate_g')]:
   mu=w['arms'][a][version];items=v.data(folder/(a+'_'+suffix+'.json'))
   assert isclose(sum(float(x[field])for x in rows),mu['net_plastic_g'])
   assert isclose(sum(x['g']for x in items),mu['mass_g'])
   assert isclose(sum(x['g']for x in items if x['node']>0),mu['moving_g'])
   assert isclose(sum(x['g']for x in items if x['kind']=='PETG'),mu['net_plastic_g'])
 assert len(poses)==18 and len(w['cases'])==10 and len(w['blocks'])==8 and w['Hz']==100
 totals=Counter();fr=0
 for p in poses:
  key=p['case'];item=p['item'];fr+=int(p['samples'])
  z=w['cases'][key] if item=='100 g' else w['blocks'][key+'_'+item]['cases']
  for name,rec in z.items():
   d=float(p[name]);assert isfinite(d) and isclose(d,rec['peak']) and isclose(d,max(rec['axis']))
   assert rec['pass_reserve']==(d<=w['rated_Nm'])
   totals[name]+=int(rec['pass_reserve'])
 assert totals==w['pass_cases_by_torque'] and fr==w['frames'] and totals['standard']==18 and totals['camera']==8
 assert isclose(w['max_peak_change_Nm'],max(abs(float(p['standard_vs_ref']))for p in poses)) and w['max_peak_change_Nm']<.0001
 assert w['geometry_at_full']['0']['standard']>w['rated_Nm']
 for filename in ('START.html','Colors.html'):
  h=(v.BASE/filename).read_text('utf8')
  assert all(a['filename']in h for a in idx['standard']['items'])
 return dict(support=dict(tracks),transfer_cases_by_torque=dict(totals),transfer_frames=fr,maximum_peak_delta_Nm=w['max_peak_change_Nm'],net_plastic_g={k:w['arms'][k]['standard']['net_plastic_g']for k in 'LF'})
