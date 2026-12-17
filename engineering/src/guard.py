"""Checks for extension and pickup registration. Static torque replication in world units.
Position error bounds compare the whole box against infinitely long ideal parallel planes.
A negative bound signals loss of margin; a finite finger may still be clear.
The corner perturbations and link-only deflections are estimates, not uncertainty statistics.
No robot or printer connection.
"""
from trial import *
from itertools import product
from collections import defaultdict
from pathlib import Path
from scipy.spatial.transform import Rotation

def extension():
 q=A(text_json(OUT/'extrema.json')['all']['geometry']['q'])
 n=fk(q);g=anchor('F')
 target=pts(n[5],TCP)
 f=[]
 def piece(key,kind,link,mass,center):
  if link<2:return
  v=center-n[2][:3,3]
  v2=A([0.,0.,mass*.001*G])
  demand=-np.dot(np.cross(v*.001,v2),n[2][:3,2])
  f.append([key,kind,link,mass,*center,v[0],demand])
 for r in g:piece(r['id'],r['kind'],r['node'],r['g'],pts(n[r['node']],r['com']))
 piece('payload100','object',5,100.,target)
 h=defaultdict(float)
 for r in f:h[r[1]]+=r[-1]
 tau=sum(h.values())
 baseline=grouped(g,100.)
 assert abs(tau+gravity(batch(q),baseline)[0,1])<1e-8
 assert abs(tau+motion(q,np.zeros((1,5)),np.zeros((1,5)),baseline)[0,1])<1e-8
 recheck={}
 for k,keys in [('all',set(h)),('zero_print',set(h)-{'PETG'}),('motors_rods_net',{'motor','shaft','object'}),('bare_motors_and_box',{'motor','object'})]:
  v=sum(h[t] for t in keys)
  recheck[k]=dict(shoulder_Nm=v,reserve_Nm=held(v),deficit_vs_rated_Nm=v-TRATED)
 with open(OUT/'extension_items.csv','w',encoding='utf-8-sig',newline='') as out:
  w=csv.writer(out);w.writerow('part,group,node,g,X,Y,Z,X_rel_shoulder,shoulder_Nm'.split(','))
  w.writerows([r[:3]+list(np.round(r[3:],7)) for r in f])
 arms={}
 for k in ['20','30','31','40','50','60','62R']:
  x=next(r for r in f if r[0]=='F'+k)
  arms[x[0]]=x[-1]/x[3]
 # Compare the effect of mass removed from one part at a time. No motor relocation is assumed.
 save_json(OUT/'extension.json',dict(q=q,tip=target,shoulder=n[2][:3,3],by_group=h,cases=recheck,
    moment_per_gram=arms,loaded_100_Nm=tau,rated_Nm=TRATED,
    mass_tip_removal_for_static_equality_g=100*(tau-TRATED)/h['object'],
    note='Fixed geometry and full horizontal extension only. Same motor and rail positioning in each subtraction. Weightless printing is a mathematical diagnostic. No ability to assemble or move without these parts is assumed.'))
 print({k:round(v,5) for k,v in h.items()},recheck,flush=True)

def tilted(x):
 t=np.deg2rad(x)
 return np.array([[np.cos(t),-np.sin(t),0],[np.sin(t),np.cos(t),0],[0.,0.,1.]])
def one(tr):
 h=history(tr,25)
 # open hand, final instant before gripping. The object is still at the station.
 ii=np.flatnonzero(h['stage']==h['stage_names'].index('grip'))[0]
 q=h['q'][ii].copy();assert abs(h['width'][ii]-tr.approach)<1.e-6
 ref=h['nodes'][5,ii]@GR0
 obj=h['box'][ii]
 assert np.linalg.norm(obj-ref@tr.item)<1e-5
 sag=np.genfromtxt(OUT/(tr.name+'_response.csv'),delimiter=',',skip_header=1)[ii,2:5]
 # Resolve the object's projected half-width on the actual closing axis; one corner of a
 # yawed box could protrude beyond a pad. Sag translation is held nominal for this test.
 ans=[]
 for deviation in [0.,.1,.25,.5,.75,1.]:
  trial=[]
  for d in (product([-deviation,deviation],repeat=5) if deviation else [np.zeros(5)]):
   t=fk(q[:5]+d)[5]@GR0
   n=t[:3,0]
   ax=abs(np.dot(obj[:3,3]-t[:3,3]-sag,n))
   half=np.abs(n@obj[:3,:3])@(tr.object*.5)
   gap=h['width'][ii]/2.-ax-half
   zrot=np.arccos(np.clip(np.dot(n,ref[:3,0]),-1,1))
   trial.append([gap,ax,half*2.,np.degrees(zrot),*d])
  worst=min(trial,key=lambda r:r[0])
  ans.append([tr.name,deviation,(tr.approach-tr.width)*.5,*worst])
 # Additional conservative placement trial: 1 mm lateral setup, .25 degree yaw about
 # table normal, and 0.30 shortfall in the measured aperture. Worst-case side only.
 sens=[]
 for deg in [0.,.1,.25,.5]:
  trial=[]
  for yaw in [-.25,.25]:
   for d in product([-deg,deg],repeat=5):
    t=fk(q[:5]+d)[5]@GR0
    n=t[:3,0]
    ax=abs(np.dot(obj[:3,3]-t[:3,3]-sag,n))+1.
    half=np.abs(n@tilted(yaw)@obj[:3,:3])@(tr.object*.5)
    gap=(tr.approach-.30)/2.-ax-half
    trial.append(gap)
  sens.append([deg,min(trial)])
 return ans,sens
def torque():
 # Differentiate mass assumptions from the general 10% contingency.
 rows=anchor('F');sensitivity={}
 for tr in testset():
  h=history(tr,100)
  vals={}
  for i,patch in [('standard',{}),('material5',{'PETG':1.05}),('motors60',{'motor':60./55.}),('wires8',{'wire':1.60}),
       ('combined',{'PETG':1.05,'motor':60./55.,'wire':1.6})]:
   other=[]
   for r in rows:
    m=patch.get(r['kind'],1.)
    other.append(dict(r,g=r['g']*m,inertia=A(r['inertia'])*m))
   vals[i]=demand(tr,h,100.,other)['summary']['overall']
  sensitivity[tr.name]=vals
 return sensitivity
def run():
 extension()
 hdr='motion,angle_error_deg,one_side_ideal_mm,remaining_one_side_mm,center_miss_mm,apparent_width_mm,skew_deg,error_J1,error_J2,error_J3,error_J4,error_J5'
 tx=torque()
 rows=[];meta={}
 for tr in testset():
  ans,sens=one(tr);rows.extend(ans)
  print(tr.name,'one side',np.round([x[3] for x in ans],2),'extra',np.round([x[1] for x in sens],2),'Nm',np.round(list(tx[tr.name].values()),3),flush=True)
  meta[tr.name]=dict(plane_margins=ans,combined_pose=sens,torque_100g_Nm=tx[tr.name])
 with open(OUT/'registration.csv','w',newline='',encoding='utf-8-sig') as f:
  w=csv.writer(f);w.writerow(hdr.split(','))
  w.writerows([[r[0],*np.round(r[1:],6)] for r in rows])
 save_json(OUT/'registration.json',dict(assumptions='Last instant open before closing, both rotation signs on each axis, ideal unbounded planes and estimated elastic translation of empty links. This screen ignores elastic rotation, chip clearance, actual alignment, pad shape and contact deformation. A negative margin calls for better centring or narrower items. Combined pose adds 1 mm placement, 0.25 degree yaw either way and 0.30 mm loss of opening. Independent mass sensitivity retains full prior reserves and 100 g. Combined mass scenario adds 5% PETG, 60 g motors, 8 g wires.',columns=hdr,cases=meta))
if __name__=='__main__':run()
