"""Generate the per-position build sheet from the actual sliced project and the screw table."""
from pathlib import Path
import csv,collections
def read(p):
 with Path(p).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def save(n,h,d):
 with Path('01_inputs',n+'.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(h.split(','));w.writerows(d)
def main():
 groups=collections.defaultdict(list)
 for r in read('02_mechanism/screws.csv'):
  k=[r[p] for p in ['arm','type','length_mm','through','application']]
  k[2]=f'{float(k[2]):g}'
  groups[tuple(k)].append(r['id'])
 out=[(*k,len(rows),' / '.join(rows)) for k,rows in groups.items()]
 assert sum(len(v) for v in groups.values())==150
 save('Fasteners','臂,螺絲,桿長 mm,穿過零件,用途,顆數,對照 screws.csv 鎖點',out)
 p=[(r['index'],r['name'],1,r['part_g'],'') for r in read('05_bambu/parts.csv') if 3<=int(r['index'])<=10]
 assert len(p)==56
 save('Printed','實體盤,代碼與名稱,安裝量,淨件 g,裝入前簽認',p)
if __name__=='__main__':main()
