"""True-size PETG sorting views. Extract the vector outline from each shipped STL,
then compute an orthographic height image for orientation and identification.
No mockups and no printer API. Output is cached only in UH_TEMP.
"""
from pathlib import Path
import os,hashlib,json
import numpy as np
from numba import njit
import trimesh,manifold3d as md
from PIL import Image
from scipy import ndimage
OUT=Path(os.environ.get('UH_TEMP','cache')).absolute()/'parts_view'
OUT.mkdir(parents=True,exist_ok=True)
LUT='projection20261216b'
@njit(cache=False)
def paint(p,w,h):
 z=np.full((h,w),-1.,dtype=np.float32)
 shade=np.zeros_like(z)
 for a in p:
  x,y,k=a[0]
  s=a[1]-a[0];t=a[2]-a[0]
  cross=s[0]*t[1]-s[1]*t[0]
  if abs(cross)<1e-9:continue
  lo=max(0,int(np.ceil(min(x,a[1,0],a[2,0]))));hi=min(w,int(1+np.floor(max(x,a[1,0],a[2,0]))))
  a1=max(0,int(np.ceil(min(y,a[1,1],a[2,1]))));a2=min(h,int(1+np.floor(max(y,a[1,1],a[2,1]))))
  for i in range(a1,a2):
   for j in range(lo,hi):
    u=((j-x)*t[1]-(i-y)*t[0])/cross
    v=((i-y)*s[0]-(j-x)*s[1])/cross
    if min(u,v,1.-u-v)<-1.e-7:continue
    depth=k+s[2]*u+t[2]*v
    if depth>z[i,j]:z[i,j]=depth
 return z

def picture(vert,faces,size,ink):
 # Use centre sampling at 14 samples per mm in the image plane. A vector contour
 # overlays this image in the final PDF. Rotation and the top face are explicit.
 sx,sy,height=size
 w,h=[int(np.ceil(x*14)) for x in [sx,sy]]
 tri=(vert*[[w/sx,h/sy,1.]]-[.5,.5,0])[faces]
 z=paint(tri,w,h)
 mask=z<-.01
 above=(z.clip(0.)/height)
 gy,gx=np.gradient(z,sy/h,sx/w)
 slope=np.sqrt(gy*gy+gx*gx+1.)
 diffuse=(.80+.45*gx+.40*gy)/slope
 edge=ndimage.maximum_filter(z,size=3)-ndimage.minimum_filter(z,size=3)
 steps=np.minimum(1.,np.maximum(0.,(edge-.17)/.20))
 shade=.078+.19*(1.-above)+.18*(.8-diffuse)+.33*steps
 for sigma,f in [(2.9,.11),(14.,.10)]:
  relief=ndimage.gaussian_filter(z.clip(0.),sigma)-z
  shade+=f*np.clip(relief/(sigma/14.),0.,1.)
 shade[mask]=0.
 rgb=np.array(list(bytes.fromhex(ink)),np.float32)
 result=255+np.clip(shade,.0,.95)[:,:,None]*(rgb-255)
 return Image.fromarray(np.uint8(result.clip(0,255)))

def render(item,ink,turn=False,back=False):
 p=Path(item['stl']);sha=hashlib.sha256(p.read_bytes()).hexdigest()
 assert sha==item['stl_sha256']
 key=f"{LUT}_{sha}_{ink}_{int(turn)}{int(back)}"
 meta=OUT/(key+'.json')
 path=OUT/(key+'.png')
 if not (meta.exists() and path.exists()):
  s=trimesh.load_mesh(p)
  assert s.is_volume
  v=s.vertices.copy()
  if back:v=v*[1.,-1.,-1.]
  if turn:v=v[:,[1,0,2]]*[-1.,1.,1.]
  v-=v.min(0)
  size=v.max(0)
  m=md.Manifold(md.Mesh(np.ascontiguousarray(v,np.float32),np.ascontiguousarray(s.faces,np.uint32)))
  assert m.status()==md.Error.NoError
  lines=m.project().to_polygons()
  assert len(lines) and np.max(np.abs(np.ptp(np.vstack(lines),axis=0)-size[:2]))<.0001
  loops=[(q*[1.,-1.]+[0.,size[1]]).tolist() for q in lines]
  v[:,1]=size[1]-v[:,1]
  pic=picture(v,s.faces,size,ink)
  pic.save(path)
  meta.write_text(json.dumps(dict(size=size.tolist(),loops=loops)),'utf8')
 return path,json.loads(meta.read_text('utf8'))
