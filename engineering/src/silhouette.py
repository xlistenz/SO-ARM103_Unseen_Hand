"""Mask-based inspection of the manufactured design, transparent background only.
Direct orthographic coverage of STL triangles, no lighting or smooth normals.
Spatial node degrees, and junctions visible in projection after occlusion, are
independent measurements. No attempt is made to infer strength from the mask.
"""
import sys,json,csv,gc
from pathlib import Path
import numpy as np, trimesh as tm
from numba import njit
from PIL import Image,ImageDraw
from scipy import ndimage as nd
from skimage.morphology import skeletonize,disk
from packet import *
from tones import SHOW
from illustrate import tube,CAPS
from loftwire import splines,read_bank
from functools import lru_cache
from shapely import Polygon, box, contains_xy
SAVE=Path('06_design')/'projection';SAVE.mkdir(exist_ok=True,parents=True)
PRE=Path('../v01')
DX=.086
PARTS=['L20','F20','L30','F30','L51','L60','F62L','F62R','F60']
@njit(cache=True)
def draw(P,F,H,W):
 # y is image-row downwards
 img=np.zeros((H,W),np.uint8)
 for i,j,k in F:
  a,b=P[i];c,d=P[j];e,f=P[k]
  f0=(e-a)*(d-b)-(c-a)*(f-b)
  if abs(f0)<1.e-9:continue
  x0=max(0,int(np.ceil(min(a,c,e))));x1=min(W-1,int(np.floor(max(a,c,e))))
  y0=max(0,int(np.ceil(min(b,d,f))));y1=min(H-1,int(np.floor(max(b,d,f))))
  if x1<x0 or y1<y0:continue
  for y in range(y0,y1+1):
   for x in range(x0,x1+1):
    s=((x-a)*(d-b)-(c-a)*(y-b))/f0
    if 0<=s<=1:
     t=((e-a)*(y-b)-(x-a)*(f-b))/f0
     if 0<=t and t+s<=1:img[y,x]=1
 return img
@lru_cache(None)
def history():return {r['id']:r for r in text_json(PRE/'04_cad/validation_parts.json')}
def old_mesh(k):
 r=history()[k];m=tm.load_mesh(str(PRE/r['stl']),process=False)
 m.apply_transform(inv(A(r['design_to_stl'])))
 return m
def unit(p):return p/np.linalg.norm(p)
def view(k,r=0):
 if k[1:] in ('20','30'):
  w=1. if k[1]=='2' else -1.
  tr=rr((1,0,0),(0,w,0),p=(0,0 if w>0 else -20.,0))
  a=np.deg2rad(r)
  # local coordinates (long, build height, transverse). Oblique projection
  # fixes the centre of the crop on the mid-depth plane.
  rule=np.array([[1.,0.,0.],[0.,np.sin(a),np.cos(a)]])
  x=rule@T(0.,-12.,0.)[:3,:]@inv(tr)
  return x,box(-17.,-25.8,40.5,25.8),(-32.,57.,-40.,40.)
 if k=='L51':
  pts_=[(-17.,51.),(-28.,49.),(-47.,59.),(-78.,68.),(-84.,74.),(-73.,88.),(-49.,83.),(-17.,59.)]
  return np.eye(4)[[0,2]],Polygon(pts_),(-91.,-7.,38.,96.)
 if k=='L60':
  return R('z',116.)[:2],box(5.55,-10.3,18.95,10.),(-6.,48.,-21.,21.)
 if k in ('F62R','F62L'):
  # Project through the two profiled flanks of the same jaw. Both rail
  # cylinders, the finger-tip contact patch and the opposing jaw are excluded.
  g=Polygon([(11.7,-3.5),(23.5,-3.1),(47.25,1.95),(47.25,5.58),(36.,5.8),(18.,4.8),(11.7,4.6)])
  return np.eye(4)[[1,2]],g,(-4.,73.,-19.,25.)
 if k=='F60':
  return np.eye(4)[:2],box(24.,-23.,50.,23.),(12.,64.,-29.,29.)
def project(m,t,shape):
 p=m.vertices@t[:,:3].T+t[:,3]
 return draw(np.ascontiguousarray(p),np.asarray(m.faces),*shape).astype(bool)
def caps_and_lines(k,data,t,shape):
 a=k[0];idx=data[k]['node']
 ns=topose(data,SHOW);x=inv(ns[k])
 covers=np.zeros(shape,bool);other=covers.copy();line=covers.copy()
 sp=splines(a,SHOW,read_bank(a,'d5'))
 n=str(idx)+str(idx+1)
 for label in [n+'g',n+'a',n+'b']+(['CG'+str(idx)+'5','C'+n,'C'+str(idx+1)+str(idx+2)] if a=='F' else []):
  p=tube(sp[label],2.0 if label[0]=='C' else 1.6)
  line|=project(p,t@x,shape)
 for key,part in data.items():
  if key==k or not (abs(part['node']-idx)<=1):continue
  m=part['mesh'];mat=t@x@ns[key]
  lo,hi=m.bounds
  lim=np.array([[a,b,c] for a in [lo[0],hi[0]] for b in [lo[1],hi[1]] for c in [lo[2],hi[2]]])
  crop=lim@mat[:,:3].T+mat[:,3]
  if (crop.max(0)<0).any() or (crop.min(0)>=shape[::-1]).any():continue
  if part['label'] in CAPS:covers|=project(m,mat,shape)
  elif part['group']!='PETG':other|=project(m,mat,shape)
 return other,line,covers
def skeleton(b,mask,mm):
 # A visible fork needs at least three stable arms at a physical test radius.
 # Long, merged ridges count as one region. Avoid the artificial image border.
 r=round(1.55/mm)
 p=nd.binary_closing(b,disk(2))
 s=skeletonize(p)
 a=np.pad(s,1)
 nbr=[a[1+i:1+i+s.shape[0],1+j:1+j+s.shape[1]] for i,j in ((0,1),(1,1),(1,0),(1,-1),(0,-1),(-1,-1),(-1,0),(-1,1))]
 cands=s & mask & (sum((u^v).astype('i1') for u,v in zip(nbr,nbr[1:]+nbr[:1]))>=6)
 seeds=nd.label(nd.maximum_filter(cands,size=round(1.38/mm)))[0]
 dots=[];phi=np.linspace(0,2*np.pi,240,endpoint=False)
 for k,sl in enumerate(nd.find_objects(seeds)):
  if not sl:continue
  sub=np.column_stack(np.where(cands[sl]))+np.array([s.start for s in sl])
  y,x=sub.mean(0)
  for r0 in (2.6,3.45,4.25,5.15):
   yy=np.rint(y+(r0/mm)*np.sin(phi)).astype(int);xx=np.rint(x+(r0/mm)*np.cos(phi)).astype(int)
   if yy.min()<0 or xx.min()<0 or yy.max()>=b.shape[0] or xx.max()>=b.shape[1]:continue
   v=p[yy,xx];n=np.count_nonzero(v^np.roll(v,1))//2
   if n>=3:
    dots.append((float(x),float(y)));break
 return s,dots
def record(k,raw,v01,data,angle=0):
 plane,g,(x0,x1,y0,y1)=view(k,angle)
 shape=int(np.ceil((y1-y0)/DX)),int(np.ceil((x1-x0)/DX))
 X=plane.copy()
 X[0]=(plane[0]-[0,0,0,x0])/DX
 X[1]=([0,0,0,y1]-plane[1])/DX
 roi=contains_xy(g,x0+np.arange(shape[1])[None,:]*DX,y1-np.arange(shape[0])[:,None]*DX)
 mats=[project(m,X,shape) for m in [v01,raw]]
 if k=='L60':roi&=mats[0] # exclude original finger loop and any original screw bore
 long=k[1:] in ('20','30')
 if long:hardware,wire,cover=caps_and_lines(k,data,X,shape)
 else:hardware=wire=cover=np.zeros(shape,bool)
 assert roi.sum()>0
 results=[];images=[]
 for label,b in zip(['v01','v02'],mats):
  for status,marks in ([('part',b),('uncovered',b|hardware|wire),('closed',b|hardware|wire|cover)] if long else [('part',b)]):
   skeleton_mask,dots=skeleton(marks,roi,DX)
   metric=dict(part=k,projection_deg=angle,version=label,mode=status,mask_pixels=int(roi.sum()),opening_pixels=int((roi&~marks).sum()),background_pct=round(100*(roi&~marks).sum()/roi.sum(),3),junctions=len(dots))
   print('view',k,angle,label,status,metric['background_pct'],len(dots),flush=True)
   results.append(metric)
   a=np.full((*shape,3),[249,249,246],np.uint8)
   a[roi]=[207,237,234];a[marks]=[73,77,94];a[b&roi]=[37,38,52]
   if status=='closed':a[cover]=[107,101,172]
   edge=roi&~nd.binary_erosion(roi,iterations=2)
   a[edge]=[19,141,137]
   pic=Image.fromarray(a);d=ImageDraw.Draw(pic)
   for x,y in dots:d.ellipse([x-6,y-6,x+6,y+6],fill='#F07D3F',outline='#FFF8DF',width=2)
   h0=k+('_oblique' if angle else '')+'_'+label+'_'+status
   pic.save(SAVE/(h0+'.png'))
   images.append(dict(id=h0,markers=dots))
 spec=dict(pixels=shape,plane=X,mm_per_pixel=DX,crop_mm=[x0,x1,y0,y1],polygon_mm=list(g.exterior.coords),illustrations=images,metrics=results)
 save_json(SAVE/(k+('_oblique' if angle else '')+'.json'),spec)
 return results
def run():
 rows=[]
 for a in 'LF':
  d=installed(a)
  for k in [u for u in PARTS if u.startswith(a)]:
   old=old_mesh(k);m=d[k]['mesh']
   for angle in ([0,34] if k[1:] in ('20','30') else [0]):
    rows+=record(k,m,old,d,angle)
  del d;gc.collect()
 with (SAVE/'summary.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
if __name__=='__main__':run()
