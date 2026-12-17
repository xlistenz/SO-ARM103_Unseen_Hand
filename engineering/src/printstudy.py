"""Screen PETG plate configurations against unsupported stroke length and sliced mass.
Compare 4 or 5 perimeters, gyroid percentages, top and bottom skins on the same machine."""
from landing import ledge
from build import *
from geom import mesh,cq
from islands import single,label_cache
from collections import defaultdict
def review(folder):
 lib=text_json(folder/'weights.json');centers=text_json(folder/'centers.json')
 label_cache(folder)
 for nm,e in lib['parts'].items():
  q=single(folder,nm,centers[nm],e)
  print(nm,q['first'],round(q['first_union_area_mm2'],2),q['floating'],q['weak'],{k:round(v[0],2) for k,v in q['open_runs_by_feature'].items() if v[0]>.9},round(e['g'],3),round(e['extra_g'],3),flush=True)
  save_json(folder/(nm+'.json'),q)
def setup(folder,back=21.10,ht=11.42):
 folder.mkdir(exist_ok=True)
 d=read('L');original=cq.Shape.importBrep(str(cachepath('L','final')/'L40.brep'))
 gear=ledge(original,back,ht);pieces={'40':mesh(gear),'51':d['L51']['mesh']}
 plates=[]
 for i,(walls,skin,density) in enumerate([(4,5,20),(4,6,20),(5,5,20),(5,6,20),(4,6,24),(5,6,28),(5,6,30)]):
  pcs=[]
  for key,p in pieces.items():
   u=R('z',90)@DIRS['-x'] if key=='40' else DIRS['-y']
   pos=(205.,51.) if key=='40' else (65.,202.)
   z=profile('leader',True,3.5 if key=='40' else 0,wall_loops=walls,bottom_shell_layers=skin,top_shell_layers=skin,
       top_shell_thickness=round(.2*skin,2),bottom_shell_thickness=round(.2*skin,2),sparse_infill_density=str(density)+'%')
   pcs.append(dict(name=f'P{i}_{key}',mesh=p.copy().apply_transform(u),settings=z,xy=pos,source=u))
  plates.append((f'{walls} {skin} {density}',pcs))
 centers=pack(folder/'input.3mf',plates);save_json(folder/'centers.json',centers)
 studio(folder,'input.3mf','sliced.3mf',0)
 audit(folder,'sliced.3mf',save_paths=True)
if __name__=='__main__':
 f=TMP/sys.argv[1]
 if 'check' not in sys.argv:setup(f,*map(float,sys.argv[2:]))
 review(f)
