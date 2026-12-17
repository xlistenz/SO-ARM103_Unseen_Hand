"""Select tilted approaches to flat-sided upright boxes from a bare table.
Screen 100 g incl reserve with continuous joint constraints checked again in cycle.py.
The boss and pad geometry, not a tip point, determines the table height.
"""
from trial import *
from contact import pads,rect
from shapely import affinity
from cycle import frame_boxes,swept_bank,relative_parts,Item,tm
def axes(p,h,off):
 return h/2-off*np.sin(np.deg2rad(p))
def windows():
 m=build_masses()
 y=np.arange(5,53.,1.)
 x=np.arange(220.,314.,1.)
 xx,yy=np.meshgrid(x,y)
 d=swept_bank()
 from shapely import Polygon
 for size in ([40.,60.,26.],[40.,54.,28.],[40.,50.,28.],[40.,68.,26.],[40.,75.,30.],[75.,75.,75.],[42.,80.,38.],[40.,44.,26.]):
  w,h,deep=size
  off=14.
  if w==75:off=10
  z=axes(yy,h,off)
  q,t=solve_plane(xx,z,yy)
  t &=valid(q)
  t &=np.max(q[...,1:4],axis=-1)<80.
  v=np.zeros(t.shape)+2.
  v[t]=held(torque(q[t],m)['net'],100.)
  res=[]
  for a in y:
   t0=(yy==a)&(v<TRATED)
   if not np.any(t0):continue
   k0=np.argmin(np.where(t0,v,5.))
   p=xx.ravel()[k0];limit=xx[t0].max()
   q0=q.reshape((-1,5))[k0]
   node=fk(q0)[5]
   rel=T(0.,0.,FRAME_TIP-off)@R('x',-a)
   ob=Item(tm.creation.box(extents=size,transform=node@GR0@rel))
   relative_parts(d,node,w)
   dist=min(ob.distance(d[k]) for k in ('B','L2','R2'))
   if dist<1.:continue
   hh=min(pts(o.tr,o.m.vertices)[:,2].min() for o in d.values())
   if hh<6.:continue
   pos=frame_boxes(rel,size)
   pp=pads().intersection(Polygon(pos[[0,1,3,2],1:]))
   if pp.area<180.:continue
   res.append([p,limit,a,z.ravel()[k0],v.ravel()[k0],hh,pp.area,dist,*q0[1:4]])
  print('size',size,'n',len(res),flush=True)
  if res:
   for j in [max(res,key=lambda q:q[1]),min(res,key=lambda q:q[4]),max(res,key=lambda q:q[0]-80*q[4])]:
    print(np.round(j,3),flush=True)
def screen(tr):
 from contact import traction,normal,rack,cop
 h=history(tr,100)
 obj=frame_boxes(h['box'][0],tr.object)
 f=h['box'][h['on']];c=A(tr.object)*.5
 z=f[:,2,3]-abs(f[:,2,:3])@c
 m=demand(tr,h,100.)['summary']
 cam=demand(tr,h,100.,text_json(D3/'optional_camera_F.json'))['summary']
 n,lo,F,M,co=traction(tr,h,np.zeros(3))
 N=normal(n,F,.45)
 pwr=rack(N,co[1],.12,np.linalg.norm(F,axis=1))[1].max()
 print(tr.name,tr.tilt,tr.inset,'z,contact',round(obj[:,2].min(),5),round(z.min(),5),'R',round(np.linalg.norm(h['center'][0,:2]),3),'tau',np.round(m['reserved'],3),'cam',round(cam['overall'],3),
       'grip',round(cop(tr)[0],1),round(N.max(),2),round(pwr,4),'grasp_z',round(co[1],2),flush=True)
 return pwr,m
def options():
 if 'native' in sys.argv:
  for x,p in [(232.,71.),(238.,69.),(240.,68.),(242.,67.)]:
   for s,y in [(14.,-2.),(15.,-2.),(16.,0.),(15.,-1.)]:
    yield LowBox('cube_'+str(int(x)),x,False,25.,75.,82.,p,s,y,0.)
  return
 for x,p in [(285.,25.),(288.,17.),(290.,16.),(292.,15.),(295.,26.)]:
  for w,s in [(40.,20.),(75.,16.),(75.,17.),(75.,18.)]:
   yield LowBox(('cube' if w==75. else 'tilt')+'_'+str(int(x)),x,False,22.,w,82. if w==75 else 62.,p,s)
def cube_candidates():
 from cycle import Item,swept_bank,relative_parts,tm
 import scipy.spatial
 d=swept_bank()
 found=[]
 lip=58.92
 for p in np.arange(10.,23.1,1.):
  for s in np.arange(15.,21.,.5):
   for rise in np.arange(-8.,7.,2.):
    x=np.arange(271.,300.,1.)
    z=axes(p,75.,s)-rise*np.cos(np.deg2rad(p))
    q,t=solve_plane(x,z,p)
    t&=valid(q)&(q[:,2]<78)
    if not t.any():continue
    # Check all closed gripper hardware except the jaws. Items are in J5 coordinates.
    ob=Item(tm.creation.box(extents=[75.,75.,75.],transform=GR0@T(0.,rise,FRAME_TIP-s)@R('x',-p)))
    relative_parts(d,np.eye(4),75.)
    dist=min(ob.distance(d[k]) for k in ('B','L2','R2'))
    if dist<3.:continue
    r=abs(gravity(batch(q[t]),grouped(anchor('F')+[dict(id='sample',node=5,g=100.,com=pts(GR0,[0.,rise,FRAME_TIP-s]),inertia=np.eye(3))]))).max(axis=1)
    a0=held(r)
    if a0.min()>.94:continue
    j=np.where(a0<=.94)[0][-1]
    ang=np.deg2rad(np.linspace(6.,p,14))
    lever=np.max(np.abs(rise*np.sin(ang)+(FRAME_TIP-s-lip)*np.cos(ang)))
    found.append([lever,(a0[j]+3./dist)*.2+lever,x[t][j],p,s,rise,dist,z,a0[j],*q[t][j][1:4]])
 if not found:return
 q=sorted(found,key=lambda r:r[1]);print('total',len(q))
 for d0 in [3.,4.,5.,6.,7.]:
  f0=[g for g in q if g[6]>=d0]
  if f0:
   print('min',d0)
   for j in f0[:2]:print(np.round(j,3))
   i=f0[0];x,p,s,rise=i[2:6]
   try:screen(LowBox('test',x,False,22.,75.,82.,p,s,rise))
   except AssertionError as e:print('no',e)
if __name__=='__main__':
 if 'cubes' in sys.argv:cube_candidates()
 elif 'trial' in sys.argv:
  d=swept_bank()
  if 'cell' in sys.argv:
   from cycle import Cell
   cell=Cell()
  for i,tr in enumerate(options()):
   if 'cell' in sys.argv and str(i) not in sys.argv:continue
   try:
    m=fk(tr.pose(0))[5]
    rel=m@GR0@tr.item
    ob=Item(tm.creation.box(extents=tr.object,transform=rel))
    relative_parts(d,m,tr.width)
    dist=min(ob.distance(d[k]) for k in ('B','L2','R2'))
    print(i,round(dist,3),'mm',end=' ')
    screen(tr)
    if 'cell' in sys.argv:cell.check(tr,5,write=False)
   except (AssertionError,ValueError) as e:print(tr.name,'invalid',str(e)[:180],flush=True)
 else:windows()
