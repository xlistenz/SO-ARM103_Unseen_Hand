"""Static reach atlas for the FIVE positioned axes. Reference origin = J1 centre; mm, deg, N m.
Within the checked angle box, search both elbow branches. Body and table checks use
installed meshes and the entire possible jaw sweep, not just the tool centre.
"""
from sweeps import *
from dyn import *
from stiffness import anchor,text_json
from scipy.optimize import minimize
TIME=time.time()
OUT=D3/'reach';OUT.mkdir(exist_ok=True)
ZERO_ROLL=2.789
NOM_MASS=100.
ECC=15.
RESERVE=1.10
DRAG=.040
def held(tau,payload=100.,ecc=ECC,drag=DRAG,factor=RESERVE):
 # Design screen only: all inertial/gravity torques could be 10% larger.
 # A 15 mm shift of the payload and a symmetric drag budget are additive.
 return factor*np.abs(tau)+drag+payload*.001*G*ecc*.001
def maxbase(payload=100.):
 return (TRATED-DRAG-G*payload*ECC*1.e-6)/RESERVE
def build_masses():
 rows=anchor('F');cam=text_json(D3/'optional_camera_F.json')
 return {i:grouped(parts,w) for i,parts,w in [('light',rows,0),('half',rows,50),('net',rows,100),('over',rows,125),('camera',cam,100)]}
def torque(q,m):
 a=np.atleast_2d(q)[:,:5]
 nodes=batch(a)
 return {k:abs(gravity(nodes,v)).max(axis=1) for k,v in m.items()}
def valid(q):
 return np.all((q>=limits[:q.shape[-1],0]-1.e-7)&(q<=limits[:q.shape[-1],1]+1.e-7),axis=-1)
def survey(scene,m):
 # 1 mm grid fixed Z and pitch. Check the best elbow branch at each point.
 xp=np.arange(15.,484.)
 res={};rows=[]
 groups=[(z,a) for z in [8,15,25,40,60,100,119,140,200,260] for a in [0,15,30,45,60,70,75,80,85,90]]
 for z,a in groups:
  samples={}
  for branch in (1,-1):
   q,t=solve_plane(xp,z,a,elbow=branch);t&=valid(q)
   v=q[t]
   if len(v)==0:continue
   assert np.max(np.abs(project(v)[:,[0,2]]-np.stack([xp[t],np.full(len(v),z)],axis=1)))<1.e-4
   tau=torque(v,m)
   for i,r in enumerate(xp[t]):
    stat,h,g=scene.test(np.r_[v[i],40.])
    if stat!='pass':continue
    t={k:w[i] for k,w in tau.items()}
    rows.append([r,z,a,branch,*v[i],h,g,*t.values()])
    if r not in samples:samples[r]=t
    else:samples[r]={k:min(x,samples[r][k]) for k,x in t.items()}
  def rangeof(key=None,threshold=TRATED):
   x=np.sort([r for r,tau in samples.items() if key is None or tau[key]<=threshold])
   if len(x)==0:return []
   return [[b[0],b[-1]] for b in np.split(x,np.where(np.diff(x)>1.1)[0]+1)]
  rec={'geometry':rangeof(),'empty':rangeof('light'),'empty_reserve':rangeof('light',maxbase(0)),
       '100_nominal':rangeof('net'),'100_reserved':rangeof('net',maxbase()),'100_camera_reserved':rangeof('camera',maxbase())}
  res[f'z{z}_a{a}']=rec
  if z==15 or z==119 and a==0:print(z,a,rec,flush=True)
 save_json(OUT/'fixed_pitch.json',res)
 table(OUT/'fixed_pitch.csv',['x','z','pitch','branch','J1','J2','J3','J4','J5','floor','rigid_capped_4mm']+list(m),rows)
 return res
def table(path,hdr,data):
 with path.open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.writer(f);w.writerow(hdr)
  for row in data:w.writerow([round(float(v),6) if isinstance(v,(np.floating,float)) else v for v in row])
def cloud(scene,m,step=5):
 # Quantise in workspace, then retain the minimum required peak static torque at each
 # location. Coordinates refer to the tip plane, not the face centre. J1=0°, J5=2.789°.
 X=np.arange(step,485,step);Z=np.arange(step,575,step)
 A0=np.arange(-100.,120.01,2.)
 hdr=['x','z','angles','geom_verified']+[k+t for k in m for t in ['_Nm','_pitch','_J2','_J3','_J4']]
 rows=[];tic=time.time();ncheck=0;nreject=0
 for j,z in enumerate(Z):
  xx,aa=np.meshgrid(X,A0,indexing='ij')
  opt=[]
  for branch in [1,-1]:
   q,v=solve_plane(xx,z,aa,elbow=branch);v&=valid(q)
   cost=np.full(v.shape+(len(m),),np.inf)
   if v.any():cost[v]=np.column_stack(list(torque(q[v],m).values()))
   opt.append((q,v,cost))
  q,v,cost=[np.concatenate(g,axis=1) for g in zip(*opt)]
  for i,x in enumerate(X):
   avail=np.flatnonzero(v[i])
   if not len(avail):continue
   seen={};n0=len(avail)
   answers=[]
   for k in range(len(m)):
    found=None
    for idx in avail[np.argsort(cost[i,avail,k])]:
     if idx not in seen:
      seen[idx]=scene.test(np.r_[q[i,idx],40.])[0]=='pass'
      ncheck+=1
      if not seen[idx]:nreject+=1
     if seen[idx]:
      found=idx;break
    if found is None:break
    b=q[i,found,1:4]
    answers.extend([cost[i,found,k],sum(b),*b])
   if answers:rows.append([x,z,n0,len(seen),*answers])
  if j%10==0:print('Atlas Z',z,'cells',len(rows),'triangle checks',ncheck,nreject,'seconds',round(time.time()-tic,1),flush=True)
 table(OUT/'tip_xz.csv',hdr,rows)
 save_json(OUT/'grid.json',dict(grid=step,pitch_deg=[-100,120,2],roll=ZERO_ROLL,yaw=0.,origin='J1 centre on table',step_1_z=step,both_elbows=True,selection='best peak gravity torque among body-clear poses; angles counts IK solutions, geom_verified counts tested until minimum certified',payload_nominal=100,drag_Nm=DRAG,multiplier=RESERVE,ECC_mm=ECC,threshold=maxbase(),cells=len(rows),checks=ncheck,failed=nreject))
 return hdr,A(rows)
def seedset(rows,idx,limit,zmin=5.,zmax=1000.,pitch=None):
 # Index in list of mass cases; choose feasible and near-boundary points for continuous refinement.
 i=4+idx*5
 near=rows[(rows[:,i]<=limit+.008)&(rows[:,1]>=zmin)&(rows[:,1]<=zmax)]
 if pitch is not None:near=near[np.abs(near[:,i+1]-pitch)<7.]
 if not len(near):return []
 high=near[np.argsort(near[:,0])[::-1]]
 return high[:6,i+2:i+5].tolist()
def optimum(scene,m,case,threshold,z0,z1,pitch,rows):
 # Local constrained continuous refinement of the atlas boundary. Nonlinear solutions
 # are independently retested against the full meshes and original inverse dynamics.
 k=list(m).index(case)
 pts0=seedset(rows,k,threshold,z0,z1,pitch)
 pts0+=[[0.,60.,-30.],[-10.,55.,25.],[23.,65.,-65.],[76.,-74.,-2.],[-25.,12.,81.]]
 def sample(p):return np.array([0.,*p,ZERO_ROLL])
 def f(p):return -project(sample(p))[0,0]
 def bound(p):
  q=sample(p);a=project(q)[0]
  t=gravity(batch(q),m[case])[0]
  return np.r_[a[2]-z0,z1-a[2],(threshold-np.abs(t))*100.]
 cons=[dict(type='ineq',fun=bound)]
 if pitch!=None:cons.append(dict(type='eq',fun=lambda v:sum(v)-pitch))
 out=[]
 for p0 in pts0:
  r=minimize(f,p0,method='SLSQP',bounds=limits[1:4],constraints=cons,options=dict(maxiter=120,ftol=1.e-8))
  if not r.success or bound(r.x).min()<-1.e-6:continue
  q=sample(r.x)
  if not valid(q):continue
  b=scene.test(np.r_[q,40.])
  if b[0]!='pass':continue
  t=gravity(batch(q),m[case])[0];tcp=project(q)[0]
  out.append(dict(x=tcp[0],radius=np.linalg.norm(tcp[:2]),z=tcp[2],pitch=r.x.sum(),q=q,torque=t,min_z=b[1],body_gap_capped=b[2]))
 return max(out,key=lambda k:k['x']) if out else None
def details(scene,m,saved):
 result={}
 for name,args in [('all',(8.,570.,None)),('low',(8.,25.,None)),('side',(60.,380.,0.)),('down',(8.,25.,90.)),('steep80',(8.,25.,80.))]:
  best={}
  for case,lim,tag in [('light',5.,'geometry'),('light',TRATED,'empty'),('light',maxbase(0),'empty_with_margin'),('net',TRATED,'100g'),('net',maxbase(),'100g_with_margin'),('camera',maxbase(),'100g_camera_margin')]:
   best[tag]=optimum(scene,m,case,lim,*args,saved)
  print(name,{k:round(v['x'],1) if v else None for k,v in best.items()},flush=True);result[name]=best
 save_json(OUT/'extrema.json',result)
 return result
if __name__=='__main__':
 S=Scene('F')
 m=build_masses()
 req=sys.argv[1] if len(sys.argv)>1 else 'all'
 if req in ('all','survey'):survey(S,m)
 if req in ('all','cloud'):hdr,saved=cloud(S,m)
 if req in ('all','details'):
  saved=np.genfromtxt(OUT/'tip_xz.csv',delimiter=',',skip_header=1)
  details(S,m,saved)
 print('seconds',time.time()-TIME)
