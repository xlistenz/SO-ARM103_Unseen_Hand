"""Additional numerical and provenance checks using only the Python standard library."""
from pathlib import Path
from collections import defaultdict
from math import isclose,isfinite
import csv
def opt(v):
 base=v.BASE/'06_design'
 index=v.data(base/'details/gallery.json')
 assert index['items']==17 and index['views']==58 and len(index['images'])==46
 html=(base/'Studio.html').read_text('utf8')
 assert index['file_sha256']==v.sha(base/'Studio.html')
 for path,digest in index['images'].items():
  full=(base/path).resolve()
  assert full.is_relative_to(v.BASE) and full.is_file() and path in html and digest==v.sha(full)
 pro=v.rows(base/'projection/summary.csv')
 for p in pro:
  assert abs(100*float(p['opening_pixels'])/float(p['mask_pixels'])-float(p['background_pct']))<=.00051
 for key in ['L20','F20','L30','F30','L51','L60','F62R','F62L','F60']:
  m=[p for p in pro if p['version']=='v02' and p['part']==key and p['projection_deg']=='0']
  assert int(next(p for p in m if p['mode']=='part')['junctions'])>=3
  if key[1:] in ('20','30'):
   curves=v.data(base/'sections'/(key+'.json'))
   assert [q['values']['fraction'] for q in curves]==[.25,.5,.75]
   assert len(m)==3
   for q in curves:
    assert len(q['profiles']['core'])>2 and q['profiles']['cover'] and q['profiles']['bus']
    assert bool(q['profiles']['cam'])==(key[0]=='F')
 d=base/'conceal/poses'
 agg=v.data(d/'result.json');pairs=v.rows(d/'pairs.csv')
 assert len(pairs)==840 and agg['views']==[[a,16] for a in range(0,360,30)]
 assert agg['pitch_mm']==.24 and len(agg['paths'])==len(set(agg['paths']))==10
 seen=defaultdict(list);by_segment=defaultdict(lambda:[0.,0.,0.]);angle={}
 for i,name in enumerate(agg['paths']):
  src=d/(name+'.json')
  assert v.sha(src)==agg['json_sha256'][name]
  q=v.data(src)
  assert q['key']==name and q['views']==agg['views'] and q['pitch']==.24
  csvfile=(v.BASE/q['source']).resolve()
  assert csvfile.is_relative_to(v.A) and q['signature']==v.sha(csvfile)
  points=v.rows(csvfile);assert len(q['snaps'])==len(q['values'])==7
  for j,n in enumerate(q['snaps']):
   line=points[n['sample']]
   assert int(float(line['carried']))==n['load']==int(2<=j<=4)
   assert n['s']==float(line['t_sec']) and n['width']==float(line['F_opening_mm'])
   for a in range(12):
    row=pairs[i*84+j*12+a]
    assert row['path']==name and int(row['phase'])==j and int(row['az_deg'])==30*a
    for cam,tag,col in [(0,'BUS','BUS'),(1,'BUS_CAM','all')]:
     result=[0.,0.,0.]
     for side,arm in enumerate('LF'):
      values=q['values'][j][side][a][cam]
      assert len(values)==7
      for segment,p in zip('01 12 23 34 45 56 CAM'.split(),values):
       assert len(p)==3 and all(isfinite(z) and z>=0. for z in p)
       if (not cam or arm=='L') and segment=='CAM':assert sum(p)==0.
       for k,z in enumerate(p):
        result[k]+=z
        by_segment[(tag,arm+'_'+segment)][k]+=z
     o,s,h=result;percent=100*(1-h/s)
     assert h<s and h<=o
     for kind,b in zip(['bare','short','H','pct'],[o,s,h,percent]):
      assert abs(float(row[kind+'_'+col])-b)<.000011
     seen[tag].append((o,s,h,percent))
 breakdown=v.data(d/'segments.json')
 for tag,table in seen.items():
  assert len(table)==agg[tag]['improved']==agg[tag]['pairs']==840
  for k,field in enumerate(['open','short','H']):
   assert abs(sum(q[k] for q in table)/840-agg[tag][field])<1e-6
  assert abs(100*(1-agg[tag]['H']/agg[tag]['short'])-agg[tag]['pct'])<1.e-6
  for k,fn in [('min',min),('max',max)]:
   j=fn(range(840),key=lambda n:table[n][-1])
   assert agg[tag][k+'_case']==[j//84,(j//12)%7,j%12]
  for name,s in breakdown[tag]['by_segment'].items():
   for i,field in enumerate(['open','short','extended']):
    assert isclose(by_segment[tag,name][i]/840,s[field],abs_tol=1.e-7)
  means=[sum(a[2] for a in table[k::12])/70 for k in range(12)]
  peaks=[max(a[2] for a in table[k::12]) for k in range(12)]
  angle[tag]=[30*y.index(min(y)) for y in (means,peaks)]
 assert angle=={'BUS':[300,270],'BUS_CAM':[330,150]}
 return dict(images=46,gallery_views=58,sections=12,pairs_per_scenario=840,
  reduction_pct={t:agg[t]['pct'] for t in seen},minimum_mean_and_peak_azimuths=angle)
def drive(v):
 start=v.A/'grip/sharing'
 tests=0
 for n in ('close_0.27','close_0.34'):
  file=start/'transfer'/(n+'.csv');data=v.data(file.with_suffix('.json'))
  assert v.sha(file)==data['sha256_csv'] and v.sha(start/(n+'.json'))==data['sha256_no_face_reference']
  assert data['residual']<1e-6 and data['direct_relative_error']<1e-7 and data['replica_error']<1.e-6
  assert len(data['cases'])==18 and len(data['rings'])==2
  original=v.data(start/(n+'.json'))
  assert len(data['condensed_C'])==15
  assert abs(data['torque_Nmm']-72.70583)<1.e-4
  min_by={};active=defaultdict(int);mins={}
  with file.open(encoding='utf-8-sig',newline='') as stream:
   rows=csv.reader(stream);next(rows)
   for i,r in enumerate(rows):
    ring,alpha,gap=map(float,r[:3]);key=(ring,alpha,gap)
    weights=list(map(float,r[6:10]))
    assert abs(sum(weights)+alpha-1)<1e-8 and min(weights)>-1e-8
    factors=list(map(float,r[10:14]))
    assert min(factors)>0. and factors[0]>=factors[1]-1.e-7
    active[key]+=1
    min_by[key]=min(min_by.get(key,1e10),factors[0])
    for u in range(3):
     ref=ring,alpha,u
     mins[ref]=min(mins.get(ref,1e10),factors[1+u])
  assert i+1==data['rows']==32238
  tests+=i+1
  for d in data['cases']:
   outer=d['outer'];a=d['fraction']
   for j,loc in enumerate(['lug','teeth','web']):
    assert isclose(mins[outer,a,j],d['arbitrary_split'][loc])
   assert len(d['by_gap'])==12
   for q in d['by_gap']:
    ref=outer,a,q['gap_um']
    assert active[ref]==q['count'] and isclose(min_by[ref],q['factor'])
    if a==0.:
     z=next(h for h in original['summary'] if h['case']=='ref' and h['relative_play_um']==q['gap_um'])
     assert isclose(q['factor'],z['min_root_factor'],rel_tol=1e-6)
 return dict(transfer_cases=tests,gear='F61',annulus_count=2)
def cabling(v):
 base=v.M/'routes'
 reroutes=0;pull={};probes={}
 for a in 'FL':
  for k in (a+'23',a+'32'):
   d=v.data(base/('refit_'+k+'.json'))
   npz=a+'_'+d['span']+'_d5.npz'
   assert d['cover']==k and d['verified'] and d['unresolved']==[] and d['bound_target_mm']>=.325
   assert v.sha(base/'bank'/npz)==d['new_sha256'] and v.sha(base/'before_refit'/npz)==d['old_sha256']
   reroutes+=d['counts']['capsule_triangle_queries']
  for key,sol in v.data(v.M/('clear_service_'+a+'.json'))['hoods'].items():
   old=sol['standard']
   if key in ('F03','L03','F43'):
    rev=v.data(v.M/('lift_'+key+'.json'))
    assert old['first_hit'] is not None
    assert rev['min_body'][5]>.23 and rev['min_flex'][7]>.60 and rev['min_bed'][9]>9.
    assert rev['n']==(342 if key=='F43' else 707)
    pull[key]=rev['n']
   else:
    assert old['first_hit'] is None and min(old[g][0] for g in ('bed','body','lead'))>0
    pull[key]=old['steps']
  pts=v.rows(base/('poses_'+a+'.csv'))
  passed=[q for q in pts if q['status']=='pass']
  assert len(pts)==8263 and len(passed)==dict(L=5741,F=5625)[a]
  assert min(float(q['wire_to_mesh_mm']) for q in passed)>.4
  data=v.data(base/'independent'/(a+'.json'));raw=base/'independent'/(a+'.csv')
  assert data['source_csv']==v.sha(base/('poses_'+a+'.csv')) and v.sha(raw)==data['result_csv']
  assert data['FCL_count']==(272 if a=='F' else 251) and data['worst_FCL_delta_mm']<.001
  assert data['clear'] and data['reference']==v.sha(base/('capsules_'+a+'.csv'))
  results=v.rows(raw)
  assert [q['i'] for q in passed]==[q['i'] for q in results] and len(results)==data['poses']
  for j,k in enumerate(['wire_to_mesh_mm','wire_pair_mm']):
   z=min(results,key=lambda t:float(t[k]))
   assert float(z[k])>0 and float(z[k])==data['closest_pair' if j else 'closest'][1+3*j]
  assert data['segment_count']==sum(int(q['segments']) for q in results)
  probes[a]=dict(samples=len(results),segments=data['segment_count'],gap=data['closest'][1],span=data['closest'][2],fcl_difference=data['worst_FCL_delta_mm'])
 assert len(pull)==24 and reroutes==31872
 return dict(extraction_samples=pull,refit_queries=reroutes,independent=probes)
def springs(v):
 folder=v.A/'snap_fitted'
 parts={p['code']:p for p in v.data(v.C/'production_parts.json')['items']}
 d=v.data(folder/'covers.json')
 assert d['main']==v.sha(v.P/'UnseenHand_SO101x102_PETG_X1C_04_v02H.3mf')
 assert d['other']==v.sha(next((v.P/'lids').glob('*.3mf')))
 assert len(d['rows'])==24
 by={p['key']:p for p in d['rows']}
 total=0;group=defaultdict(list);res=0.
 for row in v.data(v.P/'lids/cad_checked.json'):
  k=row['parent'];code=row['code']
  assert code=='J'+k and parts[code]['step_sha256']==row['step_digest'] and parts[code]['stl_sha256']==row['stl_digest']
  assert abs(row['removed_mm3']-row['calculated_removal_mm3'])<1.e-5 and row['added_mm3']<1e-7
  assert row['protrusions']==by[k]['tabs'] and by[k]['J_name']==parts[code]['part']
  for h in ([.62,.44,.32,.24] if k in ('F04','F22','F43','F52') else [.62,.44,.32]):
   forces=[]
   for c,hashkey,motion in [('H','parent_brep_digest',.21),('J','new_brep_digest',.16)]:
    test=v.data(folder/(c+k+'_'+str(h)+'.json'))
    assert test['part']==k and test['version']==c and test['hash']==row[hashkey] and test['nominal_mm']==motion
    assert test['quality_sicn_min']>0. and test['h_mm']==h and test['tets']>0 and test['mean_tab_N']>0
    res=max(res,test['free_residual_N'])
    n=test['mean_tab_N'];forces.append(n)
    assert isclose(motion*sum(test['tab_reactions_N'].values()),2*test['energy_Nmm'],rel_tol=1.e-6)
    assert isclose(sum(test['tab_reactions_N'].values())/row['protrusions'],n,rel_tol=1.e-7)
    assert test['peak_unaveraged']>test['peak_patch_util']>0.
    if h==.44:assert isclose(n,by[k][c]['tab_N'])
    total+=1
   assert forces[0]>forces[1]
   group[h].append(100*(1-forces[1]/forces[0]))
 assert total==152 and res<1e-7
 avg={str(h):sum(vals)/len(vals) for h,vals in group.items()}
 assert isclose(avg['0.44'],d['mean_reduction_pct'])
 return dict(lid_load_cases=total,max_free_residual_N=res,mean_tab_reduction_pct=avg,pairs_per_mesh={str(h):len(z) for h,z in group.items()})
