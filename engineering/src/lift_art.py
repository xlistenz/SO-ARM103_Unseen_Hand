"""Position the actual covers along the checked travel path for the service manual."""
from photo import *
from peel import trajectory
from pathlib import Path
import json
def draw(lid,which,img,n):
 parts=arm('F',cam=False,accent=True)
 path=json.loads(Path('02_mechanism/lift_'+lid+'.json').read_text('utf8'))['knots']
 target=parts[lid];tr=target.tr
 if lid=='F03':
  s={k:v for k,v in parts.items() if k=='F_01' or k.startswith(('F0','FPCB','FM1'))}
  eye=(-.28,-1.,-.14);up=(0,0,1);center=(-108.,5.,40.);span=130
 else:
  orig=tr[:3,3]
  s={k:v for k,v in parts.items() if np.min(np.linalg.norm(v.verts()-orig,axis=1))<104.}
  eye=tr[:3,:3]@np.array([.02,1.,.21]);up=tr[:3,2];center=pts(tr,[0.,0.,15.]);span=139.
 for j in which:
  s[lid]=Ref(target.mesh,tr@trajectory(path[j]),target.color)
  ray(s,img/('lift'+lid+'_%d.png'%j),eye,up=up,size=(1072,745),spp=n,origin=center,span=span)
if __name__=='__main__':
 draw('F03',[0,1,4,5,7],OUT,27)
 draw('F43',[0,2,3,4],OUT,27)
