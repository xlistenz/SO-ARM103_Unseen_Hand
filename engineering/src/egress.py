"""Geometry screen for releasing sacrificial PETG supports from the v02 prints.
Samples Studio's actual support-material paths, including interface layers.
Breakaway fragments are assumed removable one at a time. A ball can follow a curved
route, but a real handle may not. An axial tool must approach along ±X / ±Y / ±Z.
Zero-radius connectivity is a separate, less restrictive screen for closed pockets.
All coordinates are bed coordinates in mm. Does not predict interfacial adhesion.
"""
from islands import getpaths
from packet import *
from distancefield import solid_vox
import scipy.ndimage as ndi
import csv,gc,time
def support_sample(segments,spacing=.39):
 dx=segments[:,3:5];ll=np.linalg.norm(dx,axis=1)
 count=np.maximum(np.ceil(ll/spacing).astype(int),1)
 ids=np.repeat(np.arange(len(segments)),count)
 t=(np.arange(len(ids))+.5-np.repeat(np.cumsum(count)-count,count))/count[ids]-.5
 p=segments[ids,:3];p[:,:2]+=t[:,None]*dx[ids,:]
 return p,ll[ids]/count[ids]
def to_exterior(forbidden):
 # 6-connectivity disallows diagonal contact between empty cells.
 lab,count=ndi.label(~forbidden)
 k=int(lab[0,0,0])
 assert k!=0
 return lab==k
def axial(forbidden):
 v=np.zeros_like(forbidden)
 for i in range(3):
  for j in [1,-1]:
   m=forbidden if j==1 else np.flip(forbidden,axis=i)
   openline=~np.maximum.accumulate(m,axis=i)
   v|=openline if j==1 else np.flip(openline,axis=i)
 return v
def profile(obj,s,offset,spacing,radii):
 t=time.monotonic()
 pts0,weights=support_sample(s,min(.4,spacing))
 assert weights.sum()>0
 lo=np.minimum(obj.bounds[0],pts0.min(axis=0))-max(radii)-2.39
 hi=np.maximum(obj.bounds[1],pts0.max(axis=0))+max(radii)+2.39
 n=np.ceil((hi-lo)/spacing).astype(int)+1
 occ=solid_vox(obj,lo,n,spacing)
 volume_error=abs(occ.sum()*spacing**3/obj.volume-1)
 assert volume_error<.06,(volume_error,obj.bounds)
 cells=tuple(np.rint((pts0-lo)/spacing).astype(int).T)
 outer=to_exterior(occ)
 def distances(region):
  if region[cells].all():return np.zeros(len(pts0))
  return ndi.distance_transform_edt(~region)[cells]*spacing
 def stat(d,threshold,detail=False):
  bad=d>threshold+1.e-6
  result=dict(clear_fraction=1.-weights[bad].sum()/weights.sum(),max_residual_mm=max(0.,float(d.max())-threshold),
              review_length_mm=weights[bad].sum(),samples=int(bad.sum()))
  if detail and bad.any():
   q=pts0[bad];a,b=q.min(0),q.max(0)
   ix=d.argmax()
   result.update(plate_xyz=pts0[ix],source_xyz=points(pts0[ix],offset),box=[a,b])
  return result
 cerr=distances(outer)
 report={'supports_sampled':len(pts0),'support_length_mm':weights.sum(),'segments':len(s),'pitch_mm':spacing,'grid_dimensions':n,
         'voxel_volume_rel_error':volume_error,'clearance_cell_allowance_mm':spacing*1.53,
         'exterior':stat(cerr,spacing*1.53,True),'direct_zero':stat(distances(axial(occ)),spacing*1.53,True)}
 del outer,cerr
 air=ndi.distance_transform_edt(~occ).astype('f4')*spacing
 for r in radii:
  # The sampling sphere's tip need only reach the outer surface of the path.
  # Include phase allowance for the two grid roundoffs (max 2*sqrt(3)/2 cell).
  forbidden=air<r+.5*spacing
  free=to_exterior(forbidden)
  curved=distances(free)
  straight=distances(axial(forbidden))
  for label,d in [('flex',curved),('axis',straight)]:
   report[label+'_'+str(2*r)]=stat(d,r+spacing*1.53,True)
  if r==radii[0]:
   c=np.stack([np.round((pts0-lo)[:,i]/spacing).astype(int) for i in range(3)],axis=-1)
   ids=np.unique(np.ravel_multi_index(c.T,n),return_index=True)[1]
   marks=np.stack([(curved>r+spacing*1.53),(straight>r+spacing*1.53)],axis=1)
   report['map']=[pts0[ids].astype('f4'),marks[ids]]
 report['seconds']=time.monotonic()-t
 return report
def points(p,transform):return pts(transform,p)
def run(folder,parts,h=.42):
 folder=TMP/folder
 target=Path('05_bambu')/'support';target.mkdir(exist_ok=True)
 dest=TMP/'support';dest.mkdir(exist_ok=True)
 weights=text_json(folder/'weights.json')['parts'];c=text_json(folder/'centers.json')
 rows=[];review={}
 for name,record in sorted(weights.items()):
  k=name.split(' - ')[0];info=c[name]
  if parts and k not in parts:continue
  segs=[np.load(f).astype('f8') for f in (folder/'paths').glob('%d_%d_Support*.npy'%(record['plate'],record['identify_id']))]
  if not segs:continue
  s=np.concatenate(segs);p=cachepath(k[0],'final')/(k+'.npz')
  temp=dest/(k+'_'+str(h)+'.json')
  if temp.exists() and temp.stat().st_mtime>max((folder/'sliced.3mf').stat().st_mtime,p.stat().st_mtime,Path(__file__).stat().st_mtime):r=text_json(temp)
  else:
   z=np.load(p);m=tm.Trimesh(z['V'],z['F'],process=False)
   orig=T(-np.array(info['bed_to_mesh']))@info['source']
   m.apply_transform(orig)
   assert np.max(abs(m.bounds-info['box']))<.001
   r=profile(m,s,inv(orig),h,[.84,1.50])
   points,flag=r.pop('map')
   np.savez_compressed(dest/(k+'.npz'),points=points,flag=flag)
   r['part']=k;r['plate']=info['plate'];r['pose']=orig
   save_json(temp,r)
   del m,z;gc.collect()
  keys=['exterior','direct_zero','flex_1.68','axis_1.68','flex_3.0','axis_3.0']
  pct=[round(100*r[x]['clear_fraction'],4) for x in keys]
  print(k,round(r['support_length_mm']),pct,round(r['seconds'],1),flush=True)
  rows.append([k,info['plate'],r['supports_sampled'],round(r['support_length_mm'],3),*pct])
  review[k]=r
 if not parts:
  save_json(target/'accessibility.json',review)
  with (target/'accessibility.csv').open('w',encoding='utf-8-sig',newline='') as out:
   w=csv.writer(out);w.writerow(['part','plate','samples','extruded_support_length_mm']+[x+'_path_percent' for x in keys]);w.writerows(rows)
if __name__=='__main__':run(sys.argv[1],sys.argv[2:],float(os.environ.get('UH_SUPPORT','0.42')))
