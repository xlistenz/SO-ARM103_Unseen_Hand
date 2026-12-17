"""Offline time histories for teleoperation feasibility; no commands, serial I/O or servo API.
A box with flat parallel faces is transferred between two stations. Positive pitch is down.
All paths are illustrative feasibility checks, not motor settings.
"""
from reach import *
from ledger import box_inertia
from dataclasses import dataclass
@dataclass
class Trial:
 name:str
 x:float
 down:bool
 yaw:float=28.
 width:float=40.
 approach:float=62.
 @property
 def object(self):
  return A([self.width,30.,34.]) if self.down else A([self.width,44.,26.])
 @property
 def center(self):
  return np.array([0.,0.,FRAME_TIP-(8. if self.down else 14.)])
 @property
 def armcenter(self):return pts(GR0,self.center)
 @property
 def item(self):return T(self.center)
 @property
 def lip(self):return 260. if self.down else None
 @property
 def lead_offset(self):return np.zeros(6)
 @property
 def platform(self):return 0. if self.down else 82.
 def positions(self):
  low=(self.x,9.,90.) if self.down else (self.x,104.,0.)
  mid=(self.x,17.,90.) if self.down else (self.x,109.,0.)
  high=(185.,51.,76.) if self.down else (self.x,120.,0.)
  # On the elevated side approach the open fingers must leave the deposited
  # item completely before yawing back. A 16 mm loaded lift alone is insufficient.
  return low,mid,high,high if self.down else (self.x,166.,0.)
 def pose(self,i,side=1):
  a,v=solve_plane(*self.positions()[i],side=self.yaw*side)
  assert v and valid(a),a
  return a
 def homebox(self,side):return fk(self.pose(0,side))[5]@GR0@self.item
 def stages(self):
  def row(tag,t,i,side,w,location):
   return tag,t,np.r_[self.pose(i,side),w],location
  # status 0 = start station, 1 = supported entirely by the gripper, 2 = destination
  o=self.approach;w=self.width
  seq=[
   row('ready',0.,2,1,o,0),
   row('approach',2.2,1,1,o,0),
   row('descend',1.2,0,1,o,0),
   row('grip',2.,0,1,w,0),
   row('hold',.6,0,1,w,1),
   row('lift',1.2,1,1,w,1),
   row('raise',2.2,2,1,w,1),
   row('transfer',4.4,2,-1,w,1),
   row('lower',2.2,1,-1,w,1),
   row('land',1.2,0,-1,w,1),
   row('settle',.6,0,-1,w,2),
   row('release',2.,0,-1,o,2),
   row('retract',1.2,1,-1,o,2),
   row('clear',2.2,2,-1,o,2)]
  if not self.down:
   seq.extend([row('exit',3.4,3,-1,o,2),row('return',4.4,3,1,o,2),row('home',3.4,2,1,o,2)])
  else:seq.append(row('return',4.4,2,1,o,2))
  return seq
@dataclass
class Elevated(Trial):
 # Keep the item level at contact. During lifting, retract slightly and pitch
 # upwards towards a near balance of shoulder and elbow gravity moments.
 @property
 def platform(self):return 94. if self.x==300. else 102.
 def positions(self):
  z=self.platform+22.
  return (self.x,z,0.),(self.x,z+2.,0.),(300.,146.,-8.),(305.,193.,-17.5)
@dataclass
class LowBox(Trial):
 # Y of the box is vertical on the desk at pickup/set-down. X remains the closing axis.
 tilt:float=25.
 inset:float=14.
 rise:float=0.
 bias:float=-24.
 @property
 def lead_offset(self):return np.r_[0.,self.bias,0.,0.,0.,0.]
 @property
 def item(self):return T(self.center)@R('x',-self.tilt)
 @property
 def center(self):return np.array([0.,self.rise,FRAME_TIP-self.inset])
 @property
 def lip(self):return 355.
 @property
 def object(self):return A([75.,75.,75.]) if self.width>60 else A([self.width,60.,26.])
 @property
 def platform(self):return 0.
 def positions(self):
  p=self.tilt
  z=self.object[1]/2.-self.inset*np.sin(np.deg2rad(p))-self.rise*np.cos(np.deg2rad(p))
  # 0.0001 mm is only a numerical allowance for a rounded URDF centreline.
  z+=.0001
  if p>50.:
   return (self.x,z,p),(self.x,z+8.,p),(223.,77.,70.),(228.,106.,62.)
  return (self.x,z,p),(self.x,z+8.,p-2.),(293.,94.,6.),(300.,151.,-7.)
def testset():
 return [Trial('near_160',160.,True),Trial('table_180',180.,True),Trial('table_190',190.,True),
   Trial('side_300',300.,False,22.),Elevated('level_300',300.,False,22.),Elevated('edge_314',314.,False,22.),
   LowBox('cube_232',232.,False,25.,75.,82.,71.,14.,-2.,0.),
   LowBox('tilt_285',285.,False,22.,40.,62.,25.,20.),
   LowBox('cube_292',292.,False,22.,75.,82.,15.,17.)]
def trigger(w):
 return 3.+(w-2.)*81./80.
def history(tr,hz=50):
 indices=[];st=tr.stages()
 for j,(tag,t,x1,mode) in enumerate(st[1:]):
  x0=st[j][2]
  n=int(round(t*hz));a=np.linspace(0.,1.,n+1)[:,None]
  dx=x1-x0
  X=x0+a**3*(10.-15.*a+6.*a*a)*dx
  V=(30*a**2*(1.-a)**2/t)*dx
  B=(60*a*(1.-a)*(1.-2*a)/(t*t))*dx
  z=np.column_stack([X,V,B,np.full(len(X),mode),np.full(len(X),j+1)])
  indices.append(z if j==len(st)-2 else z[:-1])
 r=np.vstack(indices)
 width=r[:,5].copy();rate=r[:,11].copy();acc=r[:,17].copy()
 r[:,5]=trigger(width);r[:,11]*=81/80;r[:,17]*=81/80
 t=np.arange(len(r))/hz
 q,v,b=r[:,:6],r[:,6:12],r[:,12:18]
 on=r[:,18]==1;phase=r[:,19].astype(int)
 assert np.all(valid(q))
 ns=batch(q)
 lq=q+tr.lead_offset
 assert np.all(valid(lq))
 P=ns[5]@GR0@tr.item
 P[r[:,18]==0]=tr.homebox(1);P[r[:,18]==2]=tr.homebox(-1)
 xyz=P[:,:3,3]
 return dict(Hz=hz,t=t,q=q,leader=lq,qd=v,qdd=b,width=width,rate=rate,acc=acc,on=on,stage=phase,stage_names=[u[0] for u in st],
             box=P,center=xyz,tip=point(ns[5],TCP),nodes=ns)
def demand(tr,h,m,rows=None,reference=False):
 if rows is None:rows=anchor('F')
 q,v,b,on=[h[k] for k in ('q','qd','qdd','on')]
 mass=grouped(rows)
 # Compare a fictitious 100 g on the tip plane with the test item's own box inertia and offset centre.
 r=tr.armcenter
 orientation=GR0[:3,:3]@tr.item[:3,:3]
 payload=dict(id='example',node=5,g=m,com=r,inertia=orientation@box_inertia(m,tr.object)@orientation.T)
 g0=grouped(rows,m) if reference else grouped(rows+[payload])
 dyn=motion(q[:,:5],v[:,:5],b[:,:5],mass)
 dyn[on]=motion(q[on,:5],v[on,:5],b[on,:5],g0)
 g=gravity(h['nodes'][:6],mass)
 g[on]=gravity(h['nodes'][:6,on],g0)
 err=held(dyn,m*on[:,None])
 # 10% reserve on both motion and static cost; do not rely on beneficial acceleration cancellation.
 upper=np.maximum(err,held(g,m*on[:,None]))
 tg=np.max(abs(g),axis=0);td=np.max(abs(dyn),axis=0);te=upper.max(axis=0)
 return dict(dyn=dyn,static=g,reserved=upper,summary=dict(mass=m,static=tg,dynamic=td,reserved=te,overall=te.max(),pass_torque=bool(te.max()<=TRATED),
      rms=np.sqrt(np.mean(dyn**2,axis=0)),peak_s=h['t'][np.argmax(upper,axis=0)],
      max_inertial=np.max(np.abs(dyn-g),axis=0),angles_lo=q.min(axis=0),angles_hi=q.max(axis=0),
      speed=np.abs(v).max(axis=0),acceleration=np.abs(b).max(axis=0),time_s=h['t'][-1],duration_loaded_s=on.sum()/h['Hz']))
def analyse(tr,h):
 info={};primary=None
 for m in [0,50,100,110,125]:
  v=demand(tr,h,float(m));info[str(m)]=v['summary']
  if m==100:primary=v
 for fn in ['optional_camera_F','mass_F_00','mass_F_82']:
  v=demand(tr,h,100.,text_json(D3/(fn+'.json')));info[fn]=v['summary']
 info['at_tip']=demand(tr,h,100.,reference=True)['summary']
 # sensitivity to payload and off-centre uncertainties; never a proposed rated load
 lo=0.;hi=300.
 while hi-lo>.05:
  g=(lo+hi)*.5
  if demand(tr,h,g)['summary']['overall']<=TRATED:lo=g
  else:hi=g
 pts=h['center']
 a=np.gradient(np.gradient(pts,axis=0),axis=0)*(h['Hz']**2/1000.)
 finite=np.abs(a).max(axis=0)
 vel=np.gradient(pts,axis=0)*h['Hz']
 info['metrics']=dict(ceiling_g_screen_only=lo,accel_ms2_max=finite,accel_norm=np.linalg.norm(a,axis=1).max(),speed_max_mm_s=np.linalg.norm(vel,axis=1).max(),
   object_centres=[pts[0],pts[-1]],location_span=np.linalg.norm(pts[0]-pts[-1]),object_dims_local=tr.object,object_to_G=tr.item,plate_height=tr.platform,tip_pick=tr.positions()[0],
   leader_offset_deg=tr.lead_offset,leader_min=h['leader'].min(0),leader_max=h['leader'].max(0),
   transfer_tip=tr.positions()[2],world_xyz_min=h['tip'].min(axis=0),world_xyz_max=h['tip'].max(axis=0),
   peak_F6_deg_per_s=np.abs(h['rate']).max()*10./PITCH)
 return primary,info
def traces(tr,h,p):
 vals=np.column_stack([h['t'],h['stage'],h['on'].astype(int),h['q'],h['width'],h['tip'],h['center'],p['static'],p['dyn'],p['reserved'],h['leader'][:,:5]])
 labels=['t_sec','stage','carried','J1','J2','J3','J4','J5','L6','F_opening_mm','X','Y','Z','itemX','itemY','itemZ']+[tag+str(j+1) for tag in ['static','motion','with_reserve'] for j in range(5)]
 table(OUT/(tr.name+'.csv'),labels+['leader_J'+str(j+1) for j in range(5)],vals)
def report():
 vals={}
 for tr in testset():
  h=history(tr,100)
  p,info=analyse(tr,h)
  info['stages']=h['stage_names'];vals[tr.name]=info;traces(tr,h,p)
  print(tr.name,'static',info['100']['static'].round(4),'peak',info['100']['reserved'].round(4),'ceiling',round(info['metrics']['ceiling_g_screen_only'],2),
        'cam',round(info['optional_camera_F']['overall'],4),'tip',round(info['at_tip']['overall'],4),'a',round(info['metrics']['accel_norm'],3),flush=True)
 save_json(OUT/'trial_torque.json',vals)
if __name__=='__main__':report()
