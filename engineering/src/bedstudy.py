"""Study alternative bed pitches with separate brim, support and same-layer screens."""
from cowlprint import *
from build import plate_check
from bedreach import layer2
OPTIONS={
'F22':[-7,-5,-4,-3,-2.5,-2,-1.5,-1,-.5,0,.5,1.5,2.,2.5,3.],
'F23':[-16,-14,-13,-12.5,-12,-11.5,-11,-10.5,-10,-9.75,-9.25,-9,-8.5,-8,-7],
'F24':[-6,-5,-4,-3,-2,-1,0,.5,1.5,2,2.5,3,4,5,6],
'F05':[-8,-6,-5,-4,-3.5,-3,-2.5,-2,-1.5,-1.,-.5,0,.5,1.25,2.5],
'L43':[-17,-16,-15,-14,-13,-12.5,-12,-11.5,-11,-10.5,-9.5,-9,-8,-7,-6]}
def fit(folder,study,do=True):
 folder.mkdir(exist_ok=True)
 plates=[]
 if do:
  for k,values in study.items():
   m=raw(k,None);plate=[]
   for i,a in enumerate(values):
    u,args=settings(k,('-z',a))
    ent=k+'T%02d - test %.4f'%(i,a)
    plate.append(dict(name=ent,mesh=m.copy().apply_transform(u),xy=(45.+83.*(i%3),228.-44.*(i//3)),settings=profile(**args),source=u))
   plates.append(('Bed '+k,plate))
  plate_check(plates)
  coords=pack(folder/'input.3mf',plates)
  save_json(folder/'centers.json',coords)
  studio(folder,'input.3mf','sliced.3mf',0)
  audit(folder,'sliced.3mf',save_paths=True)
  islands.D5=folder;islands.review(folder)
 db=text_json(folder/'weights.json')['parts']
 table={}
 for n,r in sorted(db.items()):
  x=np.load(folder/'paths'/(n+'.npy')).astype(float)
  z,num=np.unique(np.round(x[:,2]+.5*x[:,6],3),return_counts=True)
  lab=n.split()[0];k=lab[:3]
  info=text_json(folder/'islands'/(lab+'.json'))
  crit=layer2(folder,n,r)
  row=dict(tilt=float(n.split()[-1]),misses=int(sum(np.diff(z)>.1601)),floating=len(info['floating']),weak=len(info['weak']),
       areas_mm2=info['first_union_area_mm2'],lengths_mm=[float(z[0]),float(z[-1])],mass=r['g'],support_g=r['extra_g'],
       last_moves=int(num[-1]),open_wall_mm=max(x[0] for f,x in info['open_runs_by_feature'].items() if 'wall' in f.lower()),**crit)
  table[lab]=row
  if not (row['floating'] or row['misses'] or row['weak']):
   print(k,*(round(row[x],2) for x in ['tilt','areas_mm2','max_open_mm','total_free_mm','open_wall_mm','mass','support_g']),flush=True)
 save_json(folder/'bed.json',table)
if __name__=='__main__':fit(TMP/'studyB',OPTIONS)
