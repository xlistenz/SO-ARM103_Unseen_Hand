"""Layer-by-layer toolpath continuity checks for the reopened project.
xy raster 0.10 mm, real per-feature widths. Each component is checked against BOTH
the preceding layer and support, independently from the order of extrusion.
"""
from deposition import *
from extrusion import settings,parse
from collections import defaultdict
import gc
from scipy import ndimage as ndi
def label_cache(folder):
 cache=folder/'features';cache.mkdir(exist_ok=True)
 with zipfile.ZipFile(folder/'sliced.3mf') as z:
  config,plates,identity=settings(z)
  for j,v in sorted(plates.items()):
   if all((cache/(identity[k]+'.npz')).exists() and (cache/(identity[k]+'.npz')).stat().st_mtime>(folder/'sliced.3mf').stat().st_mtime for k in v['items']):continue
   s=z.read(f'Metadata/plate_{j}.gcode').decode('utf-8')
   labels=defaultdict(list)
   by,extra,qty,est,err=parse(s,label_stream=labels)
   del s
   for k in by:
    lab=labels[k];assert len(lab)==len(by[k])
    l=list(dict.fromkeys(lab));idx={v:i for i,v in enumerate(l)}
    np.savez_compressed(cache/(identity[k]+'.npz'),features=l,i=np.fromiter((idx[w] for w in lab),dtype='u1'))
   del labels,by,extra;gc.collect();print('Labels',j,flush=True)
@njit(cache=True)
def slab(g,part,x,y,z=1.,extra=0.):
 for a,b,h,dx,dy,e,r,w in part:
  paint(a-dx*.5,b-dy*.5,a+dx*.5,b+dy*.5,z,max(.115,w*.5)+extra,g,x,y)
@njit(cache=True)
def indices(m):
 I=np.nonzero(m)
 return I[0].min(),I[1].min(),I[0].max()+1,I[1].max()+1
def getpaths(folder,n,m):
 a=np.load(folder/'paths'/(n+'.npy')).astype('f8')
 b=[np.load(f).astype('f8') for f in (folder/'paths').glob('%d_%d_Support*.npy'%(m['plate'],m['identify_id']))]
 if b:
  e=np.concatenate(b);e=e[np.argsort(e[:,2]+.5*e[:,6],kind='stable')]
 else:e=np.zeros((0,8))
 return a,e
def common(r):
 z=np.round(r[:,2]+.5*r[:,6],3);g=np.flatnonzero(np.diff(z)>.0005)
 assert np.all(np.diff(z)>-.001)
 return z,np.r_[0,g+1,len(r)]
def continuity(a,e,h):
 z,id=common(a);zs=np.round(e[:,2]+.5*e[:,6],3)
 origin=(a[:,:2]-np.abs(a[:,3:5])*.5).min(0)-1.
 shape=tuple((np.ceil(((a[:,:2]+np.abs(a[:,3:5])*.5).max(0)-origin+1.)/PITCH)).astype(int))
 ox,oy=origin
 root=np.zeros(shape,dtype='u1');g=root.copy()
 attached=total=0;bad=[];thin=[];first=0;per_layer=[]
 for k,(i,j) in enumerate(zip(id[:-1],id[1:])):
  r=a[i:j]
  slab(g,r,ox,oy)
  # crop before labelling floating islands, irrespective of feature or extrusion order
  lo=np.floor(((r[:,:2]-np.abs(r[:,3:5])*.5).min(0)-origin-.75)/PITCH).astype(int)
  hi=np.ceil(((r[:,:2]+np.abs(r[:,3:5])*.5).max(0)-origin+.75)/PITCH).astype(int)
  sl=tuple(slice(l,b) for l,b in zip(lo,hi))
  lab,n=ndi.label(g[sl],structure=np.ones((3,3)))
  total+=n
  if k:
   if z[i]-z[id[k-1]]>h+.001:root.fill(0)
   p,q=np.searchsorted(zs,[z[i]-h-.44,z[i]-.095])
   if q>p:slab(root,e[p:q],ox,oy,1.,.42)
   m=root[sl]
   avail=np.bincount(lab.ravel(),weights=m.ravel(),minlength=n+1)[1:] # .01 mm2 per pixel
   weight=np.bincount(lab.ravel(),minlength=n+1)[1:]
   loose=np.flatnonzero(avail<7)
   attached+=int((avail>0).sum())
   for u in loose:
    vs=np.where(lab==u+1)
    a0,b0=np.min(vs,axis=1);a1,b1=np.max(vs,axis=1)
    center=(origin+(lo+np.mean(vs,axis=1))*PITCH)
    info=[float(z[i]),round(weight[u]*PITCH**2,3),round(avail[u]*PITCH**2,3),*np.round(center,2),round((a1-a0+1)*PITCH,2),round((b1-b0+1)*PITCH,2)]
    (bad if avail[u]==0 else thin).append(info)
   per_layer.append([z[i],n,int((avail==0).sum()),float(np.min(avail/(weight+1.e-6),initial=1.)),np.sum(weight)*PITCH**2])
  else:
   first=n;attached+=n
   per_layer.append([z[i],n,0,1.,g.sum()*PITCH**2])
  root.fill(0);g,root=root,g
 return dict(components=total,anchored=attached,first=first,first_union_area_mm2=per_layer[0][-1],floating=bad,weak=thin,layers=per_layer)
def single(folder,name,meta,weight):
 k=name.split(' - ')[0];h=float(meta['config']['layer_height'])
 a,e=getpaths(folder,name,weight)
 labs=np.load(folder/'features'/(name+'.npz'));features=labs['features'];ix=labs['i']
 assert len(a)==len(ix)
 vals=continuity(a,e,h)
 trace=score(a,e,h)
 mfr={}
 for i,l in enumerate(features):
  ind=np.flatnonzero(ix==i);u=ind[np.argmax(trace[ind,6])]
  mfr[l]=[trace[u,6],*a[u,:2],trace[u,0]]
 vals.update(id=k,has_support=len(e)>0,open_runs_by_feature=mfr)
 return vals
def review(folder,only=()):
 label_cache(folder)
 db=text_json(folder/'weights.json')['parts'];centers=text_json(folder/'centers.json');allv={}
 dest=folder/'islands';dest.mkdir(exist_ok=True)
 summary=[]
 for name,m in sorted(db.items()):
  k=name.split(' - ')[0]
  if only and k not in only:continue
  cache=dest/(k+'.json')
  if cache.exists() and cache.stat().st_mtime>max(Path(__file__).stat().st_mtime,(folder/'sliced.3mf').stat().st_mtime):
   v=text_json(cache)
  else:
   v=single(folder,name,centers[name],m);save_json(cache,v)
  q=v['open_runs_by_feature'];wm=max(q,key=lambda x:q[x][0])
  wo=max([r[0] for h,r in q.items() if 'wall' in h.lower()]+[0.])
  print(k,v['anchored'],'/',v['components'],'disconnected',len(v['floating']),v['floating'][:1],'weak',len(v['weak']),wm,round(q[wm][0],2),'wall',round(wo,2),flush=True)
  del v['layers']
  allv[k]=v
  summary.append([m['plate'],k,v['first'],round(v['first_union_area_mm2'],2),v['components'],v['anchored'],len(v['floating']),sum(z[1]>.2 for z in v['floating']),len(v['weak']),v['has_support'],wm,round(q[wm][0],2),round(wo,2)])
 if not only:
  save_json(D5/'islands.json',allv)
  with (D5/'layer_checks.csv').open('w',encoding='utf-8-sig',newline='') as f:
   w=csv.writer(f)
   w.writerow(['plate','part','first_components','first_area_mm2','layer_components','touch_below_or_support','disconnected','disconnected_above_0.2mm2','contact_less_than_0.07mm2','support_generated','longest_feature','open_segment_mm','open_wall_mm'])
   w.writerows(sorted(summary))
if __name__=='__main__':
 if sys.argv[1]=='fit_studio':D5=D5/'options'
 review(TMP/sys.argv[1],sys.argv[2:])
