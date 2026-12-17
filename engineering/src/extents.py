"""Independent support-plane dimensions for shapes with different OCCT bounding
estimates after a STEP round trip. Trimmed B-splines can have different UV spans
in STEP, although their trimmed faces occupy the same physical extent."""
from geom import *
def planes(s,ref):
 p=(ref[0]+ref[1])*.5
 bbox=np.zeros((2,3))
 w=2*np.linalg.norm(ref[1]-ref[0])+16.
 for i in range(3):
  for j,sign in enumerate((-1.,1.)):
   normal=np.eye(3)[i]*sign
   x=p.copy();x[i]=ref[j,i]+sign*8.
   a=cq.Face.makePlane(w,w,tuple(x),tuple(normal))
   distance=a.distance(s)
   bbox[j,i]=x[i]-sign*distance
 return bbox
def verify_face_extents(k,s,t):
 box0=bounds(s);box1=bounds(t)
 bb=np.vstack([np.minimum(box0[0],box1[0]),np.maximum(box0[1],box1[1])])
 a=planes(s,bb);b=planes(t,bb)
 v=dict(raw_source=box0,raw_step=box1,raw_delta=np.max(abs(box0-box1)),planes_source=a,planes_step=b,plane_delta=np.max(abs(a-b)))
 print('support-plane check',k,v['raw_delta'],v['plane_delta'],flush=True)
 return v
if __name__=='__main__':
 from deliver import *
 i=0
 for a in sys.argv[1:] or ['F']:
  path=D4/('UH02H_'+tag(a)+'.step')
  data=text_json(path.with_suffix('.json'))['items']
  for s,n,l,c in readtree(path,occurrence=True):
   item=data[n.split('/')[-1]]
   k=item['id']
   if item['group']!='PETG':continue
   u=s.moved(l)
   if np.max(abs(bounds(u)-item['bounds']))>.001:
    result=verify_face_extents(k,go(single(a,k),item['placed']),u);save_json(TMP/('box_'+k+'.json'),result);i+=1
 print(i)
