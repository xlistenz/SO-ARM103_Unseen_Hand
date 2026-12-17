"""Build the 03 A data table. Revalidate every contact state against the paired CSV.
No physical test result or manufacturing tolerance is inferred from these numbers.
"""
from pathlib import Path
from collections import defaultdict
import csv,math,json,hashlib
A=Path('03_analysis')
B=Path('05_bambu')
folder=A/'grip/sharing'
def read(p):return json.loads(p.read_bytes())
def hash256(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def units(g):
 return dict(gap_um=g['relative_play_um'],factor=g['min_root_factor'],active=g['min_active'],
  worst_shares=g['column_shares'],worst_pattern=g['limiting_pattern'],phase_deg=g['phase_deg'],
  rotation_deg=g['rotation_deg'],states=g['selections'],peak_share=g['peak_share'])
def compare():
 base=read(A/'flat/report.json')['cases']
 gears={'F61':2.25,'VE':2.10,'VF':2.35}
 variants={};checks=[];count=0
 steps=[0,1,2,3,5,8,10,15,20,30,50,100]
 sources={q['code']:q for q in read(Path('04_cad/production_parts.json'))['items']}
 for code,diameter in gears.items():
  variants[code]={}
  for cond in ('close_0.27','open_0.27','close_0.34'):
   name=('' if code=='F61' else code+'_')+cond
   p=folder/(name+'.json')
   info=read(p)
   if code!='F61':
    assert info['design']['sha256']==sources[code]['step_sha256']==hash256(Path(info['design']['step']))
    assert info['design']['lug_diameter_mm']==diameter
    assert info['design']['archive_sha256']==read(B/'options/roundtrip.json')['project_sha256']
   assert abs(info['residual'])<1e-6 and info['rows']==5373
   assert len(info['load_patch_nodes'])==22 and min(info['load_patch_nodes'])>=3
   path=p.with_suffix('.csv');groups=defaultdict(list)
   rows=0
   with path.open(encoding='utf-8-sig',newline='') as f:
    for v in csv.DictReader(f):
     k=v['case'];delta=float(v['max_gap_um'])
     assert k in base and delta in steps
     assert abs(float(v['input_Nmm'])*.001-base[k]['grip']['nominal']['tau_Nm'])<1.e-10
     u=[float(v['share_'+j]) for j in ['0','90','180','270']]
     assert min(u)>-1.e-9 and abs(sum(u)-1)<1.e-8
     assert abs(float(v['peak_share'])-max(u))<1.e-8
     assert float(v['root_factor'])>0
     groups[k,delta].append(v)
     rows+=1
   assert rows==info['rows']
   count+=rows
   assert len(groups)==len(info['summary'])==36
   for q in info['summary']:
    members=groups[q['case'],q['relative_play_um']]
    assert len(members)==q['selections']
    witness=min(members,key=lambda z:float(z['root_factor']))
    assert math.isclose(q['min_root_factor'],float(witness['root_factor']),rel_tol=1e-10)
    assert q['limiting_pattern']==witness['gap_pattern']
    assert abs(q['peak_share']-max(float(v['peak_share']) for v in members))<1e-10
    assert q['min_active']==min(int(v['active']) for v in members)
    assert all(abs(q['column_shares'][i]-float(witness['share_'+str(i*90)]))<1e-10 for i in range(4))
   checks.append(dict(key=name,csv_sha256=hash256(path),json_sha256=hash256(p),step_sha256=sources[code]['step_sha256'],rows=rows,
                   nodes=info['nodes'],tetrahedra=info['tetrahedra'],residual=info['residual'],smallest_patch=min(info['load_patch_nodes'])))
   cases={case:[units(q) for q in info['summary'] if q['case']==case] for case in base}
   assert all([q['gap_um'] for q in group]==steps for group in cases.values())
   variants[code][cond]=cases
 assert count==48357
 return dict(cases={k:row['grip']['nominal']['tau_Nm'] for k,row in base.items()},gears=gears,steps=steps,variants=variants,
    checks=checks,validated_CSV_rows=count,scope='Linear elastic frictionless horn face with no axial preload. All values are numerical scenarios, not production tolerances, load ratings or control settings. Flat R160 moments only. Opening uses a reversal at the same torque magnitude. Compare stress ratios only within this model.')
if __name__=='__main__':
 out=compare()
 for key,f in out['variants'].items():
  print(key,[(kind,[round(e['factor'],3) for e in g['ref'][:8]]) for kind,g in f.items()])
 (folder/'pin_comparison.json').write_text(json.dumps(out,indent=1),'utf8')
 print('Checked CSV rows',out['validated_CSV_rows'])
