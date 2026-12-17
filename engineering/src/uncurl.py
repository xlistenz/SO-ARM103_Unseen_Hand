"""Removal study of the wrapped return at the underside of the rear board.
All local coordinates follow the unrotated cover. No connector deformation allowed.
"""
from maintain import *
def context(a='F',key='03'):
 k=a+key
 data=installed(a)
 poses=topose(data,SHOW)
 bodies={p:Item(d['mesh']) for p,d in data.items()}
 for z,v in bodies.items():v.update(poses[z])
 bodies.update(fixtures(a))
 for z,d in plugmodels(a).items():
  b=Item(d['mesh']);b.update(fk(SHOW)[d['node']]@d['tr']);bodies[z]=b
 leads=splines(a,SHOW,read_bank(a,'d5'))
 tr=poses[k];cap=bodies.pop(k)
 return tr,cap,bodies,leads
def export_context(a,key):
 tr,cap,body,leads=context(a,key);rf=inv(tr)
 print(a,key,tr.round(2),cap.m.bounds.round(1))
 for tag,v in body.items():
  if v.lower(cap)<28:
   m=pts(rf@v.tr,v.m.vertices)
   print(tag,m.min(axis=0).round(1),m.max(axis=0).round(1))
 for tag,l in leads.items():
  q=pts(rf,l)
  if np.min(np.linalg.norm(q,axis=1))<32:print(tag,len(q),q[::max(1,len(q)//16)].round(2))
if __name__=='__main__':
 for arg in sys.argv[1:]:export_context(arg[0],arg[1:])
