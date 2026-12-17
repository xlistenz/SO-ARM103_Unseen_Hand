"""Frozen numeric comparison. Running from an extracted archive reuses only the v01 row.
A fresh v01 rebuild is neither required nor implied. Values derive from each revision's
own deposition and kinematic estimates. Use the same actuator, angle and item assumptions.
"""
import csv,hashlib,json
from pathlib import Path
def csvread(p):
 with p.open('r',encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text('utf-8-sig'))
def aggregate(base):
 a=base/'03_analysis';b=base/'05_bambu'
 refs=['mass_by_item.csv','reach/extension.json','link_response_F.json','link_response_L.json','strength.csv']
 data=csvread(a/refs[0]);ext=read(a/refs[1])
 stats=read(b/'mass_time.json')['totals']['production']
 out=dict(arm={},link_details={},radius_mm=ext['tip'][0],moment_empty_Nm=ext['cases']['all']['shoulder_Nm']-ext['by_group']['object'],moment_100g_Nm=ext['cases']['all']['shoulder_Nm'],production=stats)
 def calc(rows):return round(sum(float(q['g']) for q in rows),4)
 for arm in 'LF':
  items=[z for z in data if z['arm']==arm]
  plastic=[z for z in items if z['kind']=='PETG']
  primary=[arm+p for p in ['20','30']]
  covers='03 04 05 13 22 23 24 25 32 33 34 35 41 42 43 52'.split()
  sim=read(a/('link_response_'+arm+'.json'))['sliced']['1.15']
  strength=[z for z in csvread(a/'strength.csv')if z['arm']==arm and z['mesh_mm']=='1.15']
  out['arm'][arm]=dict(total=calc(items),printed=calc(plastic),links=calc(z for z in plastic if z['id'] in primary),
      moving_printed=calc(z for z in plastic if int(z['node'])>0),covers=calc(z for z in plastic if z['id'][1:] in covers),from_J5=calc(z for z in items if int(z['node'])>=5),parts={z['id']:float(z['g']) for z in plastic})
  out['link_details'][arm]={k:dict(tip_mm=v['mm'],min_factor=min(float(n['min_point_factor']) for n in strength if n['load']==k),patch_factor=min(float(n['local_patch_factor']) for n in strength if n['load']==k))for k,v in sim['cases'].items()}
  assert abs(out['arm'][arm]['links']-sim['grams'])<.005
 out['files']={k:digest(a/k) for k in refs}
 out['files']['05_bambu/mass_time.json']=digest(b/'mass_time.json')
 return out
def run():
 old=Path('../v01');f=Path('03_analysis/comparison');f.mkdir(exist_ok=True)
 file=f/'editions.json'
 before=aggregate(old) if (old/'03_analysis/mass_by_item.csv').exists() else read(file)['v01']
 after=aggregate(Path('.'))
 out=dict(v01=before,v02H=after,scope='Independent nominal mass ledgers, X1C 0.4 mm PETG. Installed masses exclude desk clamps, camera, table, payload, supplies and external leads. Stiffness refers only to two primary links in each arm. Hardware & cable mass estimates require measurement.')
 file.write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf-8')
 with (f/'comparison.csv').open('w',encoding='utf-8-sig',newline='') as fd:
  w=csv.writer(fd);w.writerow(['arm','field','unit','v01','v02H','change','percent'])
  def row(k,name,unit,x,y):
   print(k,name,round(x,4),round(y,4),round(y-x,4),flush=True)
   w.writerow([k,name,unit,round(x,6),round(y,6),round(y-x,6),round(100*(y/x-1.),4) if x else ''])
  for a in 'LF':
   for k in ('printed','links','covers','moving_printed','from_J5','total'):
    row(a,k,'g',before['arm'][a][k],after['arm'][a][k])
   for k in before['link_details'][a]:
    row(a,k,'mm',before['link_details'][a][k]['tip_mm'],after['link_details'][a][k]['tip_mm'])
  for k in ['moment_empty_Nm','moment_100g_Nm']:row('F',k,'N m',before[k],after[k])
  for k,v in after['arm'].items():
   for tag,g in v['parts'].items():row(k,tag,'g',before['arm'][k]['parts'].get(tag,0.),g)
if __name__=='__main__':run()
