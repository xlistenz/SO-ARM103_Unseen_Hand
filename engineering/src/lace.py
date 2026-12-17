"""Cap-attached coordinate surveys for the additional PETG wire shields."""
from loftwire import *
from packet import *
from tones import SHOW
from functools import lru_cache
import sys
DIR=TMP/'lace';DIR.mkdir(exist_ok=True)
IDX={'03':[('01a',1),('01b',0)],'04':[('12a',1),('12b',0)],'23':[('23a',1)],'22':[('23b',0)],'33':[('34a',1)],'32':[('34b',0)],'42':[('45a',1),('45b',0)],'43':[('56a',1),('56b',0)],'05':[('C12',0)],'13':[('C12',1),('C23',0)],'25':[('C23',1)],'24':[('C34',0)],'35':[('C34',1)],'34':[('C45',0)],'41':[('C45',1),('C56',0)],'52':[('C56',1)]}
@lru_cache(None)
def paper(a):return text_json(cachepath(a,'final')/'manifest.json')
@lru_cache(None)
def stockbank(a):return read_bank(a,'d5')
def capxy(k,q):
 p=paper(k[0])[k]
 return fk(q)[p['node']]@p['tr']
def plines(k,key,r,step=4):
 b=stockbank(k[0]);d=paper(k[0])[k]
 out=[];joint=FLEX[key]
 for a in np.unique(np.r_[seq(joint,step),SHOW[joint-1]]):
  q=SHOW.copy()
  if joint:q[joint-1]=a
  s=splines(k[0],q,b)[key];rel=inv(capxy(k,q))
  p=pts(rel,s[::-1] if r else s)
  out.append(uniform_sample(p,201))
 mid=out[int(np.argmin(np.abs(np.unique(np.r_[seq(joint,step),SHOW[joint-1]])-SHOW[joint-1])))]
 return mid,np.array(out)
def survey(k):
 for key,r in IDX[k[1:]]:
  m,o=plines(k,key,r)
  n=max(4,round(length(m)/10));i=np.round(np.linspace(0,200,n+1)).astype(int)
  print(k,key,np.round(m[i],1).tolist(),flush=True)
  if len(o)>1:print('bounds',np.round(np.ptp(o[:,i],axis=0),0).astype(int).tolist())
if __name__=='__main__':
 print(LIMITS,flush=True)
 for k in sys.argv[1:]:survey(k)
