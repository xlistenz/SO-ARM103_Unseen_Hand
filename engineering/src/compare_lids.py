"""Compare the two cover families and bind mechanical tests to the two saved projects.
Checks across all material slots, meshes, hook reactions and BRep inputs."""
from pathlib import Path
import json,csv,math,hashlib
P=Path('05_bambu');A=Path('03_analysis/snap_fitted')
def read(path):return json.loads(path.read_bytes())
def rows(path):
 with path.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def check():
 body={q['id']:q for q in read(Path('04_cad/validation_parts.json'))}
 index={j['parent']:j for j in read(P/'lids/cad_checked.json')}
 assert len(index)==24 and set(index)<=set(body)
 mat={};pr={}
 for code,d in [('H',P),('J',P/'lids')]:
  mat[code]=read(d/'saved_parameters.json')
  pr[code]={p['name'].split(' - ')[0]:p for p in rows(d/'parts.csv')}
  assert mat[code]['sha256']==read(d/'roundtrip.json')['project_sha256']
 out=[]
 for k,rec in sorted(index.items(),key=lambda x:(x[0][0]=='F',x[0][1:])):
  old=body[k]['design_to_stl'][2][:3]
  assert max(abs(x-y) for x,y in zip(rec['normal'],old))<1e-9
  assert rec['added_mm3']<1e-6 and abs(rec['calculated_removal_mm3']-rec['removed_mm3'])<.0001
  assert rec['protrusions'] in (2,4) and rec['code']=='J'+k
  name=pr['J']['J'+k]['name']
  for ext in ('step','stl'):
   file=Path('04_cad',ext.upper()+'_lids',name+'.'+ext)
   assert sha(file)==rec[ext+'_digest']
  for data in ['material_slot','per_object_overrides']:
   assert mat['H'][data][pr['H'][k]['name']]==mat['J'][data][name]
  detail=dict(key=k,J_name=name,J_plate=rec['plate'],normal=old,tabs=rec['protrusions'])
  for code,name0 in [('H',k),('J','J'+k)]:
   result=[read(A/(code+k+'_'+str(h)+'.json')) for h in (.62,.44)]
   source=rec['parent_brep_digest' if code=='H' else 'new_brep_digest']
   for z in result:
    assert z['hash']==source and z['free_residual_N']<1.e-5
    assert max(abs(x+y) for x,y in zip(z['normal'],old))<1e-9
    assert z['peak_patch_util']>0 and z['quality_sicn_min']>0
    assert z['mean_tab_N']>0 and len(z['tab_reactions_N'])==rec['protrusions']
    assert abs(z['energy_Nmm']-.5*z['mean_tab_N']*rec['protrusions']*z['nominal_mm'])<1.e-5
   low,fine=result
   detail['angle_deg']=round(fine['bed_deg'],5)
   detail[code]=dict(g=float(pr[code][name0]['part_g']),tab_N=fine['mean_tab_N'],avg=fine['peak_patch_util'],raw=fine['peak_unaveraged'],
     adjusted=fine['assumed_extra_0p08mm'],angle_deg=fine['bed_deg'],lower_res_avg=low['peak_patch_util'],
     force_change_pct=(fine['mean_tab_N']/low['mean_tab_N']-1)*100,avg_change_pp=(fine['peak_patch_util']-low['peak_patch_util'])*100)
  detail['force_reduction_pct']=(1.-detail['J']['tab_N']/detail['H']['tab_N'])*100
  out.append(detail)
 def stats(g):
  q={}
  for f in ('raw','avg','adjusted','tab_N','force_change_pct','avg_change_pp'):
   a=[(row[g][f],row['key']) for row in out]
   q[f]=dict(low=min(a),high=max(a),mean=sum(v for v,_ in a)/len(a),over_one=sum(v>=1 for v,_ in a))
  q['grams']=sum(a[g]['g'] for a in out)
  return q
 reductions=[x['force_reduction_pct'] for x in out]
 table=dict(main=mat['H']['sha256'],other=mat['J']['sha256'],H=stats('H'),J=stats('J'),mean_reduction_pct=sum(reductions)/len(out),
    min_reduction_pct=min(reductions),max_reduction_pct=max(reductions),input_cases=96,
    method='Full extension lid. Tetrahedral anisotropic solid rotated per Bambu bed. Linear comparison with simultaneous spreading at all tabs, prescribed displacement 0.21 (H), 0.16 mm (J). Mean signed tab reactions are transverse elastic loads, not a vertical push force. Root and extension area, excluding imposed-contact layers. Engineering stress index using 20/8/5.5 MPa. 0.55 mm local averaging radius and unaveraged cell maxima. No fatigue, friction, locking force or retention claim.',rows=out)
 with (A/'covers.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f)
  w.writerow(['原蓋','備用蓋','備用盤','列印傾角 °','扣舌數','H 每舌 N','J 每舌 N','降幅 %','H 取區利用率','J 取區利用率','H 單元峰值','J 單元峰值','H 多撐 0.08','J 多撐 0.08','H 估淨重 g','J 估淨重 g'])
  for r in out:
   w.writerow([r['key'],r['J_name'],'J-L J-F J-C'.split()[r['J_plate']-1],r['angle_deg'],r['tabs'],
     round(r['H']['tab_N'],3),round(r['J']['tab_N'],3),round(r['force_reduction_pct'],2),
     *[round(r[c][key],5) for key in ('avg','raw','adjusted','g') for c in 'HJ']])
 (A/'covers.json').write_text(json.dumps(table,ensure_ascii=False,indent=1),'utf8')
 print(len(out),table['mean_reduction_pct'],table['H'],table['J'])
if __name__=='__main__':check()
