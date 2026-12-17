"""Separate STEP overlays in the same bench frame as the two neutral assemblies.
One interpolating 3-D spline and swept circular envelope per cable. Terminal volume
is a reference clearance gauge only. No electrical connection inferred from geometry.
"""
from deliver import *
from loftwire import read_bank,cables,uniform_sample,length,splines,pose_guide
from scipy.spatial import cKDTree
from scipy.spatial.distance import directed_hausdorff
import shutil
WD=D4/'wiring';WD.mkdir(exist_ok=True)
def wiretube(path,r):
 from tube import odm_tube
 p=uniform_sample(path,int(np.ceil(length(path)/1.18))+1)
 v=[V(*x) for x in p]
 edge=cq.Edge.makeSpline(v)
 tub,audit=odm_tube(p,r)
 compare=np.array([v.toTuple() for v in edge.sample(int(length(path)*8)+2)[0]])
 refs=uniform_sample(path,int(length(path)*8)+2)
 high=max(cKDTree(refs).query(compare)[0].max(),cKDTree(compare).query(refs)[0].max())
 # Adapt the integration grid to the high-knot-count 3-D spline surface.
 vl=tub.Volume(tol=1.e-6)
 expect=length(path)*np.pi*r*r
 assert abs(vl-expect)<.015*expect and high<.24,(high,vl,expect)
 return solid(tub),dict(length_polyline=length(path),spline=edge.Length(),spline_approx_upper_sample=high,radius=r,solid_mm3=vl,**audit)
def outlet(j,side):
 # Visible 3-P housing projection, with an 8.30 wide stem and a separate pull lip.
 cy=side*4.95
 def rect(width,x0,x1,zlo,zhi):return box(x0,x1,cy-width/2.,cy+width/2.,zlo,zhi)
 b=rect(8.3,-3.17,.06,-18.42,-16.4)
 b=b.fuse(rect(8.3,-3.38,.30,-20.05,-18.35),rect(9.4,-4.05,.78,-20.94,-20.),rect(8.3,-2.84,.05,-22.10,-20.85))
 return solid(b.clean())
def make(a,bankname='d5'):
 ns=fk(SHOW)
 from servo import G2M
 bank=read_bank(a,bankname);wire=cables(a,SHOW,bank)
 ass=cq.Assembly(name='UH02_'+tag(a)+'_routing_reference')
 meta={};cpts=[]
 for k,p in wire.items():
  rad=2. if k=='CAM' else 1.6
  s,props=wiretube(p,rad)
  nm='CAM_reserve_D4' if k=='CAM' else a+'_BUS_'+k
  ass.add(s,name=nm,color=col('cam' if k=='CAM' else 'bus'))
  p0=p[0];p1=p[-1];meta[nm]={**props,'entry':p0,'exit':p1}
  cpts.extend([k,i,*v] for i,v in enumerate(p))
  print(nm,round(props['spline'],3),round(props['spline_approx_upper_sample'],3),flush=True)
 for j in range(1,7):
  for sg in [-1,1] if j<6 else ([1] if a=='F' else [-1]):
   t=ns[5]@GR0@inv(G2M) if a=='F' and j==6 else ns[j-1]@VM[j]
   s=outlet(j,sg)
   nm=f'{a}_J{j}_5264_ref_'+('P' if sg>0 else 'N')
   ass.add(s,name=nm,loc=loc(t),color=col('plug'))
 f=WD/('UH02_'+tag(a)+'_wiring.step')
 ass.export(str(f),write_pcurves=True)
 with (WD/(a+'_centreline.csv')).open('w',encoding='utf-8-sig',newline='') as t:
  w=csv.writer(t);w.writerow(['route','i','X_mm','Y_mm','Z_mm']);w.writerows(cpts)
 check={};v=0
 for s,k,l,t in readtree(f,occurrence=True):
  k=k.split('/')[-1]
  check[k]=dict(valid=s.isValid(),solids=len(s.Solids()),volume=s.Volume(tol=1.e-6))
  if k in meta:
   assert abs(check[k]['volume']/meta[k]['solid_mm3']-1)<.001,k
  assert s.isValid() and len(s.Solids())==1,k
 assert len(check)==len(meta)+11
 save_json(WD/(a+'_wiring.json'),dict(view=SHOW,shape_sha256=digest(f),gauge='Projection of assumed plug dimensions, with intentional contact to motor lead stubs. Geometry only. No material or hardware to print.',cables=meta,step_read=check))
def guide_mapping(arm):
 from service import parents,LABELS
 d=installed(arm);w=topose(d,SHOW)
 pairs={'03':'01','04':'12','22':'23','23':'23','32':'34','33':'34','42':'45','43':'56'}
 data=[]
 for k,v in d.items():
  if v['label'] not in LABELS:continue
  line=pairs.get(k[1:],'CAM')
  center,axis,normal=pose_guide(w[k]);span=15.2 if v['label'].endswith('_S') else 33.04
  data.append([k,parents(arm,k),line,span,6.8,6.63,*center.round(5),*axis.round(6),*normal.round(6)])
 return sorted(data)
def release():
 with (WD/'guide_positions.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(['id','mounted_on','route','saddle_length','width','depth','x','y','z','axis_x','axis_y','axis_z','removal_x','removal_y','removal_z'])
  for a in 'LF':w.writerows(guide_mapping(a))
 out=D2/'routes'/'bank';out.mkdir(exist_ok=True)
 from loftwire import folder
 for src in sorted((TMP/'cables').glob('*_d5.npz')):
  arm,key,_=src.stem.split('_')
  shutil.copyfile(folder(arm,key,'d5'),out/src.name)
if __name__=='__main__':
 for a in 'FL':make(a)
 release()
