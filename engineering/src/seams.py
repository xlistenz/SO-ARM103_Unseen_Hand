"""OCCT check of unclassified plastic pairs at the actual mated positions."""
from deliver import *
import json
from forkbody import precise
def check(a):
 data=text_json(cachepath(a,'final')/'manifest.json')
 rows=[]
 pairs={('10','11'),('30','31')}
 report=Path('02_mechanism')/('contacts_'+a+'.csv')
 if report.is_file():
  pairs.update((r['part1'][1:],r['part2'][1:]) for r in csv.DictReader(report.open(encoding='utf-8-sig')) if r['class']=='inspect' and data.get(r['part1'],{}).get('group')==data.get(r['part2'],{}).get('group')=='PETG')
 for i,j in sorted(pairs):
  i=a+i;j=a+j
  p,q=data[i],data[j]
  v=inv(fk(SHOW)[p['node']]@p['tr'])@(fk(SHOW)[q['node']]@q['tr'])
  u=single(a,i);w=go(single(a,j),v)
  overlap=u.intersect(w)
  sols=[dict(volume_mm3=precise(s),bounds_mm=bounds(s),xyz=s.Center().toTuple()) for s in overlap.Solids()]
  print(i,j,sols[:8],flush=True)
  rows.append(dict(A=i,B=j,B_to_A=v,volume_mm3=sum(x['volume_mm3'] for x in sols),pieces=sols))
 save_json(D2/('seams_'+a+'.json'),rows)
if __name__=='__main__':
 for arm in sys.argv[1] if len(sys.argv)>1 else 'LF':check(arm)
