"""Matching cameras and true-print colours across the three candidate transitions."""
from pairview import *
from duotone import colors
import csv
out=Path('06_design/colors');out.mkdir(exist_ok=True)
keys=[r['name'].split()[0] for r in csv.DictReader(open('05_bambu/parts.csv',encoding='utf-8-sig')) if not r['name'].startswith('Q')]
assert len(keys)==56
for k,x in colors.items():PALETTE[k]=x[-1]
from hue_map import ink
def recolor(p,kind):
 for k in p:
  if k in keys:p[k]=Ref(p[k].mesh,p[k].tr,ink(k,kind))
 return p
def draw(style,view,samples):
 p,opts=posed(view) if view.startswith('duo') else show_piece(view)
 if view.startswith('duo'):
  assert set(keys)<=set(p)
  opts.update(size=(2540,1100),bleed=1.06)
 for kind in style:
  ray(recolor(p,kind),out/(kind+'_'+view+'.png'),spp=samples,**opts)
if __name__=='__main__':
 for view in sys.argv[3:]:draw(sys.argv[1],view,int(sys.argv[2]))
