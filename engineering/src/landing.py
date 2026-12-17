"""Give both wrist mounts a continuous landing beneath the M5 entry rebate.
The added U-shaped footprint ends at the existing bounding plane of the print bed.
It does not enter the motor's swept rectangle or change any bolted shoulder.
"""
from geom import *
from frames import pinfo
def ledge(s,back=20.30,height=11.78):
 u=inv(pinfo('wrist')[2])
 a=box(-height,height,-25.90,-back,50.23,53.30)
 b=box(-9.42,9.42,-26.80,-22.75,48.04,53.80)
 boost=go(a.cut(b),u)
 out=s.copy().fuse(boost)
 return solid(out.clean())
if __name__=='__main__':
 from build import *
 from islands import single,label_cache
 from arrival import project,basis,clash
 from insertpath import placed
 from casefix import selftest
 from horns import tools_fit
 d=installed('F');ns,P=placed(d,[0.,0.,0.,0.,2.789,41.475])
 s=cq.Shape.importBrep(str(cachepath('F','final')/'F40.brep'))
 loc=TMP/'footdesign';loc.mkdir(exist_ok=True)
 plates=[]
 for i,(back,ht) in enumerate([(21.10,11.42),(20.30,11.78),(21.55,10.68)]):
  g=ledge(s,back,ht)
  print('candidate',i,round(g.Volume()-s.Volume(),2),selftest('wrist',g),tools_fit('wrist',g),flush=True)
  k='U'+str(i)
  m=mesh(g);assert m.is_volume
  w=m.copy().apply_transform(ns[4]@d['F40']['tr'])
  a=basis([0,1,0]);assert not clash(project(P['FM5'],a,True),project(w,a,False))
  a=basis([1,0,0])
  for key in ['FM4','FM4H','FM4I','FJ4Z']:assert not clash(project(w,a,True),project(P[key],a,False))
  ori=R('z',90)@DIRS['-x'];m.apply_transform(ori)
  for j,pr in enumerate(['leader','load']):
   pcs=dict(name=k+pr,mesh=m.copy(),xy=[70.+125*j,120.],settings=profile(pr,True,3.5),source=ori)
   if not j:plates.append((k,[pcs]))
   else:plates[-1][1].append(pcs)
 centers=pack(loc/'input.3mf',plates)
 save_json(loc/'centers.json',centers)
 studio(loc,'input.3mf','sliced.3mf',0)
 lib=audit(loc,'sliced.3mf',save_paths=True)
 label_cache(loc)
 for nm,e in lib['parts'].items():
  q=single(loc,nm,centers[nm],e)
  print(nm,q['first'],round(q['first_union_area_mm2'],2),q['floating'],q['weak'],{k:round(v[0],2) for k,v in q['open_runs_by_feature'].items()},round(e['g'],3),round(e['extra_g'],3),flush=True)
  save_json(loc/(nm+'.json'),q)
