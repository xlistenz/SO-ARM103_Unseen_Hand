"""Screen common unshifted angles for simultaneous master and replica on a single table."""
from lowpick import *
from contact import cop
def plan(w=75.,n=0):
 d=swept_bank()
 l=Scene('L');f=Scene('F')
 rows=anchor('F')
 keep=[]
 score=[]
 for a in np.arange(25.,90.1,1.):
  q=solve_plane(267.,24.,a)[0]
  q6=trigger(w)
  l.place(np.r_[q,q6]);f.place(q);ll=24.-min(l.table()[4:]);ff=24.-min(f.table()[4:])
  for off in [14.,16.,18.,20.,22.]:
   for y in [-9.,-6.,-4.,-2.,0.,2.,4.]:
    z=axes(a,75. if w>60 else 60.,off)-y*np.cos(np.deg2rad(a))
    if z-ll<7. or z-ff<9.:continue
    x=np.arange(175.,310.,1.)
    q,t=solve_plane(x,z,a)
    t&=valid(q)&(q[:,2]<78.)
    if not t.any():continue
    obj=[75.]*3 if w==75. else [40.,60.,26.]
    ob=Item(tm.creation.box(extents=obj,transform=GR0@T(0.,y,FRAME_TIP-off)@R('x',-a)))
    relative_parts(d,np.eye(4),w)
    dist=min(ob.distance(d[k]) for k in ('B','L2','R2'))
    if dist<2.5:continue
    r=abs(gravity(batch(q[t]),grouped(rows+[dict(id='sample',node=5,g=100.,com=pts(GR0,[0.,y,FRAME_TIP-off]),inertia=np.eye(3))]))).max(axis=1)
    a0=held(r)
    if a0.min()>.96:continue
    j=np.where(a0<=.96)[0][-1]
    tr=LowBox('case',x[t][j],False,22.,w,82. if w==75 else 62.,a,off,y)
    area,c,J,b=cop(tr)
    ang=np.deg2rad(np.linspace(min(50.,a),a,11))
    lever=np.max(np.abs((y-c[0])*np.sin(ang)+(FRAME_TIP-off-c[1])*np.cos(ang)))
    X=x[t][j];rad=X+y*np.sin(ang[-1])-off*np.cos(ang[-1])
    score.append([X,lever,rad,a,off,y,dist,z,z-ll,z-ff,a0[j],q[t][j][3]])
 data=np.array(score)
 for limit in (8.,14.,20.,27.):
  cand=data[(data[:,8]>limit)&(data[:,1]<2.5)]
  if not len(cand):continue
  print('over',limit,'x,lever,R,p,d,y,gap,z,zL,zF,tau,J4',w,len(cand),flush=True)
  print(cand[np.argsort(-cand[:,2]+cand[:,1])[:3]].round(2))
def high():
 m=build_masses()
 l=Scene('L')
 for z in [36,55,75,95,120,155]:
  for a in [30.,40.,50.,60.,70.,80.]:
   x=np.arange(160.,310.)
   q,t=solve_plane(x,z,a)
   t&=valid(q)
   if not t.any():continue
   u=held(torque(q[t],m)['net'])
   good=x[t][u<.96]
   if len(good):print(z,a,min(good),max(good),round(min(u),2),flush=True)
if __name__=='__main__':
 high()
 plan(75.);plan(40.)
