"""Build the offline optical study from the 840 measured pairs; no re-rendering here."""
from pathlib import Path
import csv, json, math, hashlib
D=Path('06_design/conceal')
T=D/'poses'
def load(f):return json.loads(f.read_bytes())
def sum3(*rows):return [sum(z) for z in zip(*rows)]
def measure(a):return (1-a[2]/a[1])*100 if a[1] else None
def dataset():
 stat=load(T/'result.json')
 raw=list(csv.reader((T/'pairs.csv').open(encoding='utf-8-sig')))
 assert len(raw)==841 and len(raw[0])==14
 out=[]
 for i,k in enumerate(stat['paths']):
  f=T/(k+'.json');p=load(f)
  assert hashlib.sha256(f.read_bytes()).hexdigest()==stat['json_sha256'][k]
  assert hashlib.sha256(Path(p['source']).read_bytes()).hexdigest()==p['signature']
  steps=[]
  for j,info in enumerate(p['snaps']):
   assert abs(10*info['width']-round(10*info['width']))<.000001
   assert abs(info['angles']['L'][5]-(3+(info['width']-2)*81/80))<.00001
   angles=[]
   for u in range(12):
    q=raw[1+84*i+12*j+u]
    assert q[:6]==[k,str(j),str(info['s']),str(info['load']),str(u*30),'16']
    packet=[]
    for cam in (0,1):
     r=[p['values'][j][a][u][cam] for a in (0,1)]
     z=sum3(*r[0],*r[1]);perc=measure(z)
     assert max(abs(t-float(y)) for t,y in zip(z+[perc],q[6+4*cam:10+4*cam]))<.000011
     packet.append(dict(arm=r,tot=z,pct=perc))
    angles.append(packet)
   steps.append(dict(sec=info['s'],grams=100*info['load'],w=info['width'],angles=angles))
  out.append(dict(path=k,steps=steps))
 z={'meta':stat,'cases':out}
 breakdown={}
 for cam,tag in enumerate(('BUS','BUS_CAM')):
  a=[pair[cam] for c in out for s in c['steps'] for pair in s['angles']]
  assert len(a)==840
  w=sum3(*(q['tot'] for q in a))
  assert abs(measure(w)-stat[tag]['pct'])<.0000001
  def split(side,seg):
   xyz=[v/len(a) for v in sum3(*(q['arm'][side][seg] for q in a))]
   return dict(open=xyz[0],short=xyz[1],extended=xyz[2],gain=measure(xyz),
     share_H_pct=100*xyz[2]*len(a)/w[2],increased=sum(q['arm'][side][seg][2]>q['arm'][side][seg][1] for q in a))
  shares={name+'_'+key:split(side,seg) for side,name in enumerate('LF') for seg,key in enumerate('01 12 23 34 45 56 CAM'.split()) if seg<6 or (side and cam)}
  assert abs(sum(f['share_H_pct'] for f in shares.values())-100)<.000001
  index=max(range(len(a)),key=lambda j:a[j]['tot'][2])
  breakdown[tag]=dict(by_segment=shares,largest=[index//84,(index//12)%7,index%12],case=a[index]['tot'],case_pct=a[index]['pct'])
 return z,breakdown
def build():
 z,b=dataset()
 (T/'segments.json').write_text(json.dumps(b,indent=1,allow_nan=False),'utf8')
 src=Path(__file__).with_suffix('.html').read_text('utf8')
 src=src.replace('@@MEASURE@@',json.dumps(z,separators=(',',':'),allow_nan=False))
 assert '@@' not in src
 (D/'paths.html').write_text(src,encoding='utf8',newline='\n')
 for k,t in b.items():print(k,sorted(t['by_segment'],key=lambda q:-t['by_segment'][q]['extended'])[:4],t['largest'],t['case_pct'])
if __name__=='__main__':build()
