"""Local compliance screen of the actual open L51 and L60 against the saved deposition paths.
External load magnitudes only. Contact slip, fastener loads and dynamic or ergonomic limits
are deliberately not inferred. Dimensions mm. Coordinates returned in the CAD part frame.
"""
from drive import *
import trimesh as tm
from shapely.geometry import Polygon,LineString,Point
from scipy.spatial import cKDTree
import gc,sys
BASE=cachepath('L','final');OUT=D3/'palm';OUT.mkdir(parents=True,exist_ok=True)
def mesh(k):
 z=np.load(BASE/(k+'.npz'))
 return tm.Trimesh(z['V'],z['F'],process=False)
def coordinates():
 m=mesh('L60').apply_transform(R('z',116.))
 sections=[]
 for h in [0.48,0.9,1.7,2.6,3.4,4.25,5.0,5.50]:
  cut=m.section([0.,0.,1.],[0.,0.,h])
  allrings=sorted([Polygon(l[:,:2]) for l in cut.discrete if len(l)>3],key=lambda v:-v.area)
  # Pick only the three new windows, nearest the declared local centres.
  targets=[(14.5,0.),(11.8,7.),(10.,-7.8)]
  chosen=[next((i for i,c in enumerate(allrings) if i and c.contains(Point(x,y))),None)for x,y in targets]
  if None in chosen:continue
  g=[]
  for idx in chosen:
   a=allrings[idx]
   tm0=[(a.exterior.distance(b.exterior),j)for j,b in enumerate(allrings) if idx!=j]
   dd,j=min(tm0)
   tag='perimeter' if j==0 else ('window' if j in chosen else 'existing aperture')
   g.append(dict(area=a.area,nearest=tag,gap=dd,centre=list(a.centroid.coords)[0]))
  sections.append(dict(z=h,gaps=g,piece_count=len(allrings)))
 assert len(sections)>=5
 save_json(OUT/'L60_section.json',dict(measure='2D distance in plane of the three added windows to all other contour edges. Sampled planes away from rim fillets, no 3D minimum implied.',rotation_deg=116.,planes=sections,minimum=min(u['gap'] for rec in sections for u in rec['gaps'])))
 print('measured',len(sections),min(u['gap'] for rec in sections for u in rec['gaps']),flush=True)
def run(k,size):
 path=BASE/(k+'.brep')
 loc=DIR/(k+'_'+str(size)+'.npz')
 if not loc.exists() or loc.stat().st_mtime<path.stat().st_mtime:
  for j in range(4):
   try:shape(path,size,retry=j);break
   except Exception:
    if j==3:raise
 dat=np.load(loc);x,t,V=dat['xyz'],dat['tet'],dat['vol']
 bed=TMP/os.environ.get('UH_ACTIVE_STUDIO','canopy_studio')
 obj=next(n for n in text_json(bed/'centers.json') if n.startswith(k+' - '))
 rot=np.array(text_json(bed/'centers.json')[obj]['source'])[:3,:3]
 surface=boundary(t,len(x))
 if k=='L60':
  tr=R('z',116.)[:3,:3];xp=x@tr.T
  xx,yy,zz=xp.T
  # inner faces of the ring around the finger near x=39 and +-y
  fix=surface&(np.linalg.norm(x[:,:2],axis=1)<9.6)&(x[:,2]<.45)
  select=surface&(xx>=33.)&(xx<=44.)&(zz<-15.4)&(zz>-24.6)&(abs(yy)<12.2)
  s=select&(yy>4.);v=select&(yy< -4.)
  print('support and patches',fix.sum(),s.sum(),v.sum(),np.round(np.median(xp[s],axis=0),1),np.round(np.median(xp[v],axis=0),1),flush=True)
  pressure=[('finger_plus',s,tr.T@[0.,5.,0.]),('finger_minus',v,tr.T@[0.,-5.,0.]),('out_of_plane',s,tr.T@[0.,0.,2.])]
  note='Ideal clamp on underside of drive face near the hub (r<9.6 mm and z<0.45). 5 N applied on each inner wall in separate cases, or 2 N sideways; not a motor rating.'
 else:
  mate=mesh('L50');tr,ot=[np.asarray(text_json(BASE/'manifest.json')[k0]['tr'])for k0 in ('L51','L50')]
  assert np.allclose(tr,ot)
  rand=tm.sample.sample_surface(mate,450000,seed=7021)[0]
  tree=cKDTree(np.vstack([rand,mate.vertices]))
  gap=tree.query(x)[0]
  fix=surface&(gap<.27)
  support=surface&(x[:,0]<-54.)&(x[:,0]>-81.)&(x[:,2]>58.)
  grip=support&(x[:,2]>75.)
  left=support&(x[:,1]>8.)
  pressure=[('lift',grip,[0.,0.,-6.]),('side_load',left,[0.,-4.,0.]),('pull',grip,[-5.,0.,0.])]
  note='L51 clamped on surface nodes within 0.27 mm of sampled mating L50 geometry. Independent loads through a patch near the distal grip. Fixed interface is stiffer than a real fastened grip.'
 print(k,'nodes',len(x),'fixed',fix.sum(),'elements',len(t),flush=True)
 assert fix.sum()>10 and all(p.sum()>5 for _,p,f in pressure)
 rho,vol=density(x,t,V,bed,obj,sigma=1.0)
 ff=[]
 for tag,sel,d in pressure:
  f=np.zeros_like(x);loadpatch(f,sel,d);ff.append(f@rot.T)
 mat=x@rot.T
 out=[]
 for (sig,u,err),(tag,sel,d) in zip(evaluate_load(mat,t,V,k,ff,np.repeat(fix[:,None],3,axis=1),rho**1.60),pressure):
  dx=u@rot
  cm=x[t].mean(axis=1)
  val=screen(sig,cm,V*rho,np.ones(len(t),bool),1.25)
  distance=cKDTree(x[fix]).query(cm)[0]
  away=screen(sig,cm,V*rho,distance>2.,1.25)
  out.append(dict(load=tag,N=d,loaded=int(sel.sum()),centroid=x[sel].mean(0),weighted_motion=np.linalg.norm(dx[sel].mean(axis=0)),peak_mm=np.max(np.linalg.norm(dx,axis=1)),full=val,outside_2mm=away,residual=err,worst_quality=float(dat['quality'][np.argmax(safety_ratio(strengths(sig)))] )))
  print(tag,round(out[-1]['peak_mm'],4),round(1/val['raw_ratio'],3),round(1/val['patch_ratio'],3),round(1/away['raw_ratio'],3),flush=True)
 save_json(OUT/(k+'_'+str(size)+'.json'),dict(part=k,mesh_mm=size,nodes=len(x),elements=len(t),fixed=int(fix.sum()),sliced_g=vol*DENS,orientation=rot,notes=note,minimum_tet_vol=V.min(),minSICN=dat['quality'].min(),p01SICN=np.quantile(dat['quality'],.01),slivers=int((dat['quality']<.03).sum()),tiny_fraction_volume=V[dat['quality']<.03].sum()/V.sum(),cases=out))
if __name__=='__main__':
 coordinates()
 for k in [v for v in sys.argv[1:] if not v.startswith('-')]:
  for z in (([.90] if k=='L51' else [.54]) if '--fine' in sys.argv else ([1.35,1.] if k=='L51' else [.92,.68])):
   run(k,z);gc.collect()
