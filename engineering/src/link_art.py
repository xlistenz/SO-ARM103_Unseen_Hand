"""Compare the actual STEP solids in the same orthographic view within a family."""
from photo import *
from links import getlink,norm
from geom import mesh
def render():
 out=OUT/'analysis';out.mkdir(exist_ok=True)
 for a,keys,col in [('F','VV','follower'),('L','WV','leader')]:
  for i,p in enumerate(['upper','fore']):
   for key in ['T',keys[i]]:
    k=a+str(i+2)+'0'+key
    item=Ref(mesh(getlink(p,a,key)),np.linalg.inv(norm(p)),col if key!='T' else 'station')
    ray({k:item},out/(k+'.png'),eye=(-.13,1.,.24),up=(0,0,1),span=206.,origin=(-3.,13.,0),size=(1140,529),spp=45)
if __name__=='__main__':render()
