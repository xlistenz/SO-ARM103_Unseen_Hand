"""Continuous straight insertion on triangulated CAD at the mounting pose.
Receiver face normal points out along d, entrant face points toward -d.
Project visible and hidden triangles, clip pairs to positive overlap in XY,
maximize the linear height difference at each polygon vertex. This covers
every translation from +infinity to the seat. Clearances at exact sliding
contacts remain print- and tolerance-dependent. Ignore remote flexible wire.
"""
from insertpath import *
from plugcheck import block
import shapely as sh
Q=[0.,0.,0.,0.,2.789,41.475]
AX={x:np.eye(3)[i] for i,x in enumerate('XYZ')}
AX.update({'-'+x:-a for x,a in list(AX.items())})
@njit(cache=True)
def polygon_test(m,b,ii,jj):
 # m = moving in reversed winding, b = fixed, both CCW
 u=np.empty((12,2));v=np.empty((12,2));best=0.;area=0.;npair=0
 maxx,maxy=0.,0.
 for k in range(len(ii)):
  a=m[ii[k]];t=b[jj[k]]
  for c in range(3):u[c,0]=a[c,0];u[c,1]=a[c,1]
  n=3
  for r in range(3):
   x0=t[r,0];y0=t[r,1]
   dx=t[(r+1)%3,0]-x0;dy=t[(r+1)%3,1]-y0
   h=0
   for j in range(n):
    x1=u[j,0];y1=u[j,1];x2=u[(j+1)%n,0];y2=u[(j+1)%n,1]
    sa=dx*(y1-y0)-dy*(x1-x0);sb=dx*(y2-y0)-dy*(x2-x0)
    if sa>=0.:
     v[h,0]=x1;v[h,1]=y1;h+=1
    if (sa<0.)!=(sb<0.):
     w=sa/(sa-sb)
     v[h,0]=x1+w*(x2-x1);v[h,1]=y1+w*(y2-y1);h+=1
   if h<3:
    n=0
    break
   n=h
   for j in range(h):u[j,0]=v[j,0];u[j,1]=v[j,1]
  if n<3:continue
  ar=0.
  for j in range(1,n-1):
   ar+=(u[j,0]-u[0,0])*(u[j+1,1]-u[0,1])-(u[j,1]-u[0,1])*(u[j+1,0]-u[0,0])
  if ar<2.e-9:continue
  val=0.
  for j in range(n):
   d=0.
   for z in range(2):
    f=a if z==0 else t
    x1=f[1,0]-f[0,0];x2=f[2,0]-f[0,0];y1=f[1,1]-f[0,1];y2=f[2,1]-f[0,1]
    x=u[j,0]-f[0,0];y=u[j,1]-f[0,1]
    rec=1./(x1*y2-x2*y1)
    d+=(2*z-1)*(f[0,2]+rec*((f[1,2]-f[0,2])*(x*y2-y*x2)+(f[2,2]-f[0,2])*(y*x1-x*y1)))
   val=max(val,d)
   if d>best:best=d;maxx=u[j,0];maxy=u[j,1]
  if val>1.e-4:area+=ar/2.;npair+=1
 return best,area,npair,maxx,maxy
def project(mesh,M,flip):
 t=(mesh.vertices@M)[mesh.faces]
 if flip:t=t[:,::-1,:]
 a=t[:,1]-t[:,0];b=t[:,2]-t[:,0];keep=(a[:,0]*b[:,1]-a[:,1]*b[:,0])>1.e-9
 t=np.ascontiguousarray(t[keep])
 return t,t.min(axis=1),t.max(axis=1)
def clash(X,Y):
 m,lm,hm=X;b,lb,hb=Y
 sl=(lm[:,2]<hb[:,2].max()-.00001)&(lm[:,:2]<hb[:,:2].max(0)-.00001).all(1)&(hm[:,:2]>lb[:,:2].min(0)+.00001).all(1)
 if not np.any(sl):return
 sr=(hb[:,2]>lm[sl,2].min()+.00001)&(lb[:,:2]<hm[sl,:2].max(0)-.00001).all(1)&(hb[:,:2]>lm[sl,:2].min(0)+.00001).all(1)
 if not np.any(sr):return
 ik=np.flatnonzero(sl);jk=np.flatnonzero(sr)
 def boxes(a,b):return sh.box(a[:,0],a[:,1],b[:,0],b[:,1])
 tree=sh.STRtree(boxes(lb[sr],hb[sr]))
 i,j=tree.query(boxes(lm[sl],hm[sl]))
 i=ik[i];j=jk[j]
 use=lm[i,2]<hb[j,2]-.00001
 if not np.any(use):return
 v,h,n,x,y=polygon_test(m,b,i[use],j[use])
 if v>1.e-4:return dict(projected_axial_block_mm=v,area_sum_mm2=h,triangle_pairs=n,at_uv=[x,y])
def schedule(a,P):
 def group(*t):return [k for k in P if any(k.startswith(a+s) for s in t)]
 def names(t):return [a+k for k in t.split()]
 def joint(i):return group(str(i)+'0H',str(i)+'0I') if a=='L' or i<=4 else group('5bolt')
 def serv(i):return names('M%d M%dH J%dZ'%(i,i,i))+([a+'M%dI'%i] if i<5 else [])
 events=[];main=[];wrist=[]
 def add(tag,axis,u,box=main,fasten=[]):
  if isinstance(u,str):u=names(u)
  if isinstance(fasten,str):fasten=names(fasten)
  events.append((tag,axis,u,list(box),fasten))
  box+=u+fasten
 main+=names('00')
 add('01/M1','X',serv(1),fasten=group('00A','00B'))
 add('02/retainer','Z','01',fasten=group('01C'))
 add('03/plate','Y','02')
 add('04/board','-X',group('PCB_'),fasten=group('02P'))
 add('05/pan','X','10',fasten=joint(1))
 add('06/lift-seat','Z','11')
 add('07/M2','Z',serv(2),fasten=group('10A','10B','11A','11B'))
 add('08/upper','Z','20',fasten=joint(2))
 add('09/M3','X',serv(3),fasten=group('20A','20B'))
 add('10/fore','X','30',fasten=joint(3))
 add('11/wrist-seat','X','31')
 add('12/M4','X',serv(4),fasten=group('30A','30B','31A','31B'))
 wrist+=names('40')
 add('13/M5','Y','M5',wrist,group('40A'))
 add('14/horn','X','M5H',wrist,'J5Z')
 add('15/cuff','X','50',wrist,joint(5))
 if a=='L':
  add('16/handle','-Z','51',wrist,'51D1')
  add('17/M6','Z','M6',wrist,group('50A','50B'))
  add('18/drive','Y','M6H',wrist,'J6Z')
  add('19/trigger','Y','60',wrist,joint(6))
 else:
  add('16/M6','X','6servo13 6servo18',wrist,'6casebolt41 6casebolt46 6casebolt47 6casebolt48')
  add('17/drive','X','6horn',wrist)
  add('18/pinion','X','61',wrist,'6screw')
 for sign in [-1,1]:add('20/M5connector'+str(sign),'-X','plug'+str(sign),wrist)
 add('21/wrist','X',wrist,main,joint(4))
 assert len(set(main))==len(main),[k for k in main if main.count(k)>1]
 return events
def check(a,quick=False):
 data=installed(a);ns,P=placed(data,Q)
 for sign in [-1,1]:P[a+'plug'+str(sign)]=block(5,sign,'step').apply_transform(ns[4]@VM[5])
 out=[];tic=time.time()
 for key,axis,move,hold,screws in schedule(a,P):
  M=basis(AX[axis]);memo={};bad={}
  for i,j in itertools.product(move,hold):
   # The motor proxy contains its mating receptacle and internal pin blocks.
   # A test of the plug's surrounding access cannot include its own socket.
   if i.startswith(a+'plug') and j==a+'M5':continue
   if quick:
    v=probe([P[i]],[P[j]],AX[axis],.23)
    if v>.0001:bad[(i+'/'+j)]=float(v)
   else:
    v=P[i].bounds@M;w=P[j].bounds@M
    if v[:,2].min()>=w[:,2].max()-.00001:continue
    if (np.minimum(v.max(0),w.max(0))[:2]-np.maximum(v.min(0),w.min(0))[:2]).min()<.00001:continue
    for k in [i,j]:
     if k not in memo:memo[k]=project(P[k],M,k==i)
    r=clash(memo[i],memo[j])
    if r:bad[i+'/'+j]=r
  out.append(dict(stage=key,from_axis=axis,insert=move,receiver=hold,then_fasten=screws,mesh_flags=bad))
  print(a,key,axis,len(move),len(hold),bad,round(time.time()-tic,1),flush=True)
 if not quick:save_json(OUT/('insertion_'+a+'.json'),dict(pose=Q,method='Projected triangle overlap on continuous straight approach. Stage units are subassemblies. Mesh flags require CAD checks. Screw shanks seat separately. Plugs 5 use stepped envelopes excluding their own receptacle, no flexible leads or caps.',steps=out))
 return out
if __name__=='__main__':
 for a in sys.argv[1]:check(a,'quick' in sys.argv)
