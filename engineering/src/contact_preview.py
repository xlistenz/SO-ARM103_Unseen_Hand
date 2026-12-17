"""Check prototype geometry with the calibrated joint frames, clamps and cable entry."""
from screen_links import *
from desk import clamps,keepout,CLAMP_X,CLAMP_Y
def replace(data,subs):
 d=dict(data)
 for k,id in subs.items():
  z=np.load(TMP/'cages'/(id+'.tri.npz'));m=tm.Trimesh(z['V'],z['F'],process=False)
  assert m.is_volume and m.body_count==1
  d[k]={**d[k],'mesh':m}
 return d
def clearance(a,subs,choice='B',w=42.,limit=.81):
 old=proto(a,choice);d=replace(old,subs)
 p=linkmeshes(d,w);p0=linkmeshes(old,w)
 for k in subs:
  o=Item(p[k]);u=Item(p0[k])
  if k[1:]=='00':
   M=inv(J[0])
   for name,t in {**clamps(),**keepout()}.items():
    o1=Item(t);o1.update(M)
    print(k,name,round(o.distance(o1),3),'from',round(u.distance(o1),3))
   f=p[k].copy().apply_transform(J[0])
   for i in range(2):
    x,y=np.mgrid[CLAMP_X-8.75:CLAMP_X+9:.5,CLAMP_Y-7.25:CLAMP_Y+7.5:.5]
    rays=np.c_[x.ravel(),y.ravel()*(1 if i==0 else -1),np.full(x.size,100.)]
    points,j,_=f.ray.intersects_location(rays,np.tile([0.,0.,-1.],(x.size,1)),multiple_hits=False)
    ok=abs(points[:,2]-17.5)<.02
    print(k,'clamp',i,ok.sum()/x.size,'area',ok.sum()*.25,'zmax',points[:,2].max(),flush=True)
  for j,q in p.items():
   if k==j or d[k]['node']!=d[j]['node']:continue
   r=Item(q)
   if o.lower(r)>limit and u.lower(r)>limit:continue
   g=o.distance(r);g0=u.distance(Item(p0[j]))
   if g<limit or g0<limit:
    if abs(g-g0)>.0005 or g<.001 and len(sys.argv)>2 and sys.argv[-1]=='verbose':print(k,j,round(g,4),'from',round(g0,4),flush=True)
if __name__=='__main__':
 for arg in sys.argv[1:]:
  if arg=='verbose':break
  a=arg[0];subs={i.split('=')[0][1:].replace('_',a):i.split('=')[1] for i in arg[2:].split(',')} if '=' in arg else {a+arg[1:3]:arg[3:]}
  print(a,subs)
  clearance(a,subs)
