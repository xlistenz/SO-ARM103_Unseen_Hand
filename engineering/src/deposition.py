"""Extrusion footprints and inter-layer support check. Uses Studio toolpaths, not CAD
silhouettes. Classify contiguous runs over open air, locate both-ended bridges and
unanchored starts. The result prioritises details for manual review. All in mm.
"""
from studio import *
from numba import njit
from collections import Counter
import csv
A=np.asarray
D5=Path('05_bambu')
PITCH=.10
@njit(cache=True)
def paint(x0,y0,x1,y1,z,r,grid,ox,oy):
 ax=x0-ox;ay=y0-oy;bx=x1-ox;by=y1-oy
 dx=bx-ax;dy=by-ay;d=dx*dx+dy*dy
 if d<.000001:return
 for i in range(max(0,int((min(ax,bx)-r)/PITCH)),min(grid.shape[0],int((max(ax,bx)+r)/PITCH)+1)):
  px=i*PITCH-ax
  # prune by line slope
  if abs(dx)>1.e-6:
   t=px/dx;q=r/abs(dx);y0a=min(ay+max(0.,t-q)*dy,ay+min(1.,t+q)*dy)
   y1a=max(ay+max(0.,t-q)*dy,ay+min(1.,t+q)*dy)
  else:y0a,y1a=min(ay,by),max(ay,by)
  for j in range(max(0,int((y0a-r)/PITCH)),min(grid.shape[1],int((y1a+r)/PITCH)+1)):
   py=j*PITCH-ay
   t=min(1.,max(0.,(px*dx+py*dy)/d))
   if (px-t*dx)**2+(py-t*dy)**2<=r*r:grid[i,j]=z
@njit(cache=True)
def score(r,e,h):
 # project onto an XY grid for the previous layer, previous strands, and supports
 x0=r[:,0].min()-6.;y0=r[:,1].min()-6.
 shape=(int((r[:,0].max()-x0+6.)/PITCH)+1,int((r[:,1].max()-y0+6.)/PITCH)+1)
 below=np.full(shape,-3.,dtype=np.float32);sup=below.copy();same=below.copy()
 out=np.zeros((len(r),11))
 first=0;j=0
 while first<len(r):
  z=round((r[first,2]+.5*r[first,6])*1000.)/1000.
  while j<len(e) and e[j,2]+.5*e[j,6]<z-.1:
   x,y,q,dx,dy,g,hr,w=e[j]
   paint(x-dx*.5,y-dy*.5,x+dx*.5,y+dy*.5,q+.5*hr,.66,sup,x0,y0)
   j+=1
  last=first
  while last<len(r) and abs(r[last,2]+.5*r[last,6]-z)<.0003:
   x,y,_,dx,dy,g,hr,w=r[last]
   a=x-dx*.5;b=y-dy*.5
   d=np.hypot(dx,dy);count=max(1,int(np.ceil(d/.135)));step=d/count
   out[last,0]=z;out[last,1]=d
   free=0.;nozzle=0.
   for k in range(count):
    u=(k+.5)/count
    ix=int(round((a+u*dx-x0)/PITCH));iy=int(round((b+u*dy-y0)/PITCH))
    if ix<0 or iy<0 or ix>=shape[0] or iy>=shape[1]:continue
    on=z<.201 or z-below[ix,iy]<h+.03
    on_support=z-sup[ix,iy]<h+.43
    side=abs(z-same[ix,iy])<.0005
    if not on:out[last,2]+=step
    if not on and not on_support:
     out[last,3]+=step
     free+=step
     if not side:
      nozzle+=step;out[last,4]+=step
     else:nozzle=0.
    else:free=0.;nozzle=0.
    out[last,5]=max(out[last,5],free)
    out[last,6]=max(out[last,6],nozzle)
    if k==0:out[last,7]=1 if (on or on_support or side) else 0.
    if k==count-1:out[last,8]=1 if (on or on_support or side) else 0.
    if hr>.30:out[last,9]=1
    if on_support and not on:out[last,10]+=step
   paint(a,b,a+dx,b+dy,z,max(.375,.5*w+.255),same,x0,y0)
   last+=1
  assert last>first
  for i in range(first,last):
   x,y,_,dx,dy,g,hr,w=r[i]
   paint(x-dx*.5,y-dy*.5,x+dx*.5,y+dy*.5,z,max(.325,.5*w+.168),below,x0,y0)
  first=last
 return out
def footprint(folder,name,db=None,config=None):
 paths=folder/'paths'
 k=name.split(' - ')[0]
 if db is None:db=text_json(folder/'weights.json')['parts']
 m=db[name];id=m['identify_id']
 a=np.load(paths/(name+'.npy')).astype('f8')
 b=[np.load(f).astype('f8') for f in paths.glob('%d_%d_Support*.npy'%(m['plate'],id))]
 if b:
  e=np.concatenate(b);e=e[np.argsort(e[:,2]+.5*e[:,6],kind='stable')]
 else:e=np.zeros((0,8))
 if config is None:config=text_json(folder/'centers.json')
 meta=config[name]
 out=score(a,e,float(meta['config']['layer_height']))
 end=a[:,:2]+a[:,3:5]*.5;start=a[:,:2]-a[:,3:5]*.5
 # Detect starts disconnected from all earlier neighbours in the layer, including support.
 move=np.r_[True,(np.linalg.norm(end[:-1]-start[1:],axis=1)>.7)|(np.diff(out[:,0])>.01)]
 init=np.where(move&(out[:,7]==0.))[0]
 ix=np.r_[np.flatnonzero(move),len(out)]
 lengths=np.diff(np.r_[0.,np.cumsum(out[:,1])][ix])
 idx=np.flatnonzero((out[ix[:-1],7]==0)&(lengths>1.5))
 risks=[]
 for j in idx:
  t=ix[j];z=ix[j+1]
  ss=out[t:z]
  ok=np.flatnonzero((ss[:,8]>0)|(ss[:,7]>0)|(ss[:,4]<ss[:,1]-.005))
  length=ss[:(ok[0] if len(ok) else len(ss)),1].sum()
  if len(ok):length+=ss[ok[0],6]
  if length>.99:risks.append([t,round(float(length),2),out[t,0],*start[t].round(3)])
 bridge=out[:,9]>.5
 worst=np.argmax(out[:,6])
 bb=meta['box'];first=(out[:,0]<.205)
 return dict(id=k,lines=len(a),layers=len(np.unique(out[:,0])),first_volume_mm3=a[first,5].sum()*np.pi*.875**2,first_area_eq_mm2=a[first,5].sum()*np.pi*.875**2/.20,
   support_path_count=len(e),total_length=out[:,1].sum(),over_previous_gap=out[:,2].sum(),unsupported=out[:,3].sum(),unsupported_or_unanchored=out[:,4].sum(),
   bridge_length=out[bridge,1].sum(),max_nozzle_run=out[worst,6],max_nozzle_xyz=[*a[worst,:2],out[worst,0]],max_nozzle_bridge=bool(bridge[worst]),
   max_nonbridge_run=out[~bridge,6].max(initial=0),bridges_over_5=int((out[:,6]>5).sum()),detached_starts=len(risks),worst_starts=sorted(risks,key=lambda p:-p[1])[:15])
def run(folder,selected=()):
 db=text_json(folder/'weights.json')['parts']
 co=text_json(folder/'centers.json');data={}
 for name,v in sorted(db.items()):
  if selected and name.split(' - ')[0] not in selected:continue
  t=footprint(folder,name,db,co);k=t['id'];data[k]=t
  if selected or t['max_nozzle_run']>7 or t['detached_starts']:
   print(k,'supports',t['support_path_count'],'bridge',round(t['max_nozzle_run'],1),round(t['max_nonbridge_run'],1),
       'starts',t['detached_starts'],[[x[1],x[2],*x[3:]] for x in t['worst_starts'][:1]],flush=True)
 print('summary',len(data),sum(v['detached_starts'] for v in data.values()),flush=True)
 if not selected:
  save_json(folder/'deposit.json',data)
 return data
if __name__=='__main__':run(TMP/sys.argv[1],sys.argv[2:])
