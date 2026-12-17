"""Flat desk transfer. Keep the original start and end stations. No divider or obstacles.
Shift the raised loaded yaw arc down, keep the higher empty return.
Reports are numerical examples only. Do not command a robot with these tables.
"""
from block_test import *
import trial,response,cycle,guard
from itertools import product
from dataclasses import dataclass
from dataclasses import replace
FLAT=D3/'flat'
FLAT.mkdir(exist_ok=True,parents=True)
@dataclass
class Low(Trial):
 depth:float=30.
 carry:tuple=(160.,21.,90.)
 @property
 def object(self):return A([40.,self.depth,34.])
 @property
 def lip(self):return None
 def stages(self):
  # A return at low height risks clipping the (stationary) test piece.
  s=super().stages()
  assert tuple(i[0] for i in s[6:8])==('raise','transfer')
  for j in (6,7):
   q,ok=solve_plane(*self.carry,side=self.yaw*(1. if j==6 else -1.))
   assert ok and valid(q)
   a,b,x,i=s[j]
   s[j]=a,b,np.r_[q,self.width],i
  return s
def pair():return [Low('flat_160',160.,True),Low('flat_block',160.,True,depth=64.)]
def clearance(hz=25):
 c=cycle.Cell()
 cycle.OUT=FLAT if hz==25 else FLAT/'dense'
 cycle.OUT.mkdir(parents=True,exist_ok=True)
 for tr in pair():
  m=c.check(tr,hz,True)
  assert m['minima']['table_F']>8.99
  assert m['while_turning']['item_bottom']>11.99
  assert m['while_turning']['item_nonjaw_cap20']>15.
  assert m['minima']['wire_external_F_cap6']>.2
if __name__=='__main__' and 'moves' in sys.argv:clearance(100 if 'dense' in sys.argv else 25)
def catalog():
 # Establish what drives the choice between a high and a low horizontal move.
 # Grid used only for screening transfer postures; clearance claims are reserved for
 # the subsequently evaluated path. No extrapolation of cable limits across this grid.
 tr=pair()[0]
 x,z,p=[a.ravel().astype(float) for a in np.meshgrid(np.arange(140,196),np.arange(17,54),np.arange(72.,90.01,.5),indexing='ij')]
 q,ok=solve_plane(x,z,p)
 n0=len(q)
 idx=ok & (q[:,3]<=84.) & (q[:,3]>=-83.) & (q[:,1]>=-82.) & (q[:,1]<=78.) & (q[:,2]>=-77.) & (q[:,2]<=80.)
 x,z,p,q=[a[idx] for a in [x,z,p,q]]
 m=len(q)
 pl=dict(id='sample',node=5,g=100.,com=tr.armcenter,inertia=np.eye(3))
 tau=[]
 corners=np.array(list(product([-20.,20.],[-32.,32.],[-17.,17.])))
 low=[]
 for j in range(0,m,1500):
  ns=batch(q[j:j+1500])
  tau.append(held(gravity(ns,grouped(anchor('F')+[pl]))))
  G0=ns[5]@GR0@tr.item
  low.append((G0[:,2,:3]@corners.T).min(axis=1)+G0[:,2,3])
 torque=np.vstack(tau);floor=np.concatenate(low)
 peak=torque.max(axis=1);limits=np.argmax(torque,axis=1)+1
 robust=(q[:,3]<=82.5+1.e-5) & (floor>=12.-1.e-6)
 upright=robust & (abs(p-90)<1.e-5)
 fixed=upright & (abs(x-160.)<1.e-5)
 best=np.flatnonzero(fixed)[np.argmin(peak[fixed])]
 assert np.allclose([x[best],z[best],p[best]],tr.carry)
 def desc(i):
  return dict(R=x[i],Z=z[i],pitch=p[i],j4=q[i,3],item_clearance=floor[i],demand_Nm=peak[i],axis=limits[i])
 summary={}
 for name,valid0 in [('low',robust),('upright',upright),('upright_160',fixed),('divider_34',robust&(floor>=34.-1.e-6))]:
  if np.any(valid0):summary[name]=dict(count=int(np.sum(valid0)),best=desc(np.flatnonzero(valid0)[np.argmin(peak[valid0])]))
 table(FLAT/'straight_candidates.csv',['x','z','pitch','J2','J3','J4','floor_64','static_reserved_Nm','axis','upright_160'],np.column_stack([x,z,p,q[:,1:4],floor,peak,limits,fixed]))
 print('grid',n0,m,summary,flush=True)
 save_json(FLAT/'choice.json',dict(scanned=n0,geometric_and_angle_filter=m,selected=desc(best),summary=summary,
  criteria='Transfer-posture search only. R=140..195, Z=17..53 by 1 mm, pitch=72..90 by 0.5 degrees. Keep at least 12 mm below a full-depth sample and 1.5 degrees below the tested J4 ceiling. Prefer exactly upright orientation and constant R=160 to minimize change for hand guidance. Only the selected path has full two-arm checks.'))
def aggregate(a):
 return max(np.linalg.norm(a,axis=1))
def deflect(tr,h,main,rows):
 q=h['q'][:,:5]
 hc=dict(h,center=h['center']+h['box'][:,:3,:3]@A(main['cg']))
 fs,sag=response.linkcombine('F',hc,rows,None,item_g=main['g'])
 # Compute the rigid angle perturbations at the actual sample corners, then add
 # the nominal translational and rotational bending from the two beam models.
 angular=np.zeros_like(sag)
 for comp,(n,k) in zip(fs,[(2,'upper'),(3,'fore')]):
  info=text_json(D3/'fea'/(comp['model']+'_1.15_print.json'))
  A0=h['nodes'][n]@response.frame(k)
  angular+=response.dot(A0[:,:3,:3],(comp['wrench']@A(info['C']).T)[:,3:])
 corners=np.array(list(product(*[(-x/2,x/2) for x in tr.object])))
 box=h['box']
 xyz=corners@box[:,:3,:3].transpose(0,2,1)+box[:,None,:3,3]
 yaw=h['stage']==7;indices=h['on']
 flex=sag[:,None,:]+np.cross(angular[:,None,:],xyz-h['tip'][:,None,:])
 clearance={};worst=np.full(len(q),np.inf);angle=np.zeros(len(q))
 for deg in [0.,.25,.5,1.]:
  v=np.full(len(q),np.inf)
  for diff in product(*([[-deg,deg]]*5)) if deg else [np.zeros(5)]:
   pert=batch(q+diff)[5]@GR0@tr.item
   bottom=(pert[:,None,2,:3]*corners).sum(2)+pert[:,None,2,3]+flex[:,:,2]
   v=np.minimum(v,bottom.min(axis=1))
  clearance[str(deg)]=v[yaw].min()
  if deg==.5:worst=v
 bdiff=xyz[:,:,2]+flex[:,:,2]
 out=dict(max_tip_flex_mm=aggregate(sag),max_rotation_deg=np.degrees(aggregate(angular)),
      max_flex_mm_in_swing=aggregate(sag[yaw]),min_underside_mm_at_yaw=clearance,
      down_at_contact_max_mm=max(0.,-float(bdiff[indices].min())))
 return out,sag,worst
def evaluate():
 catalog()
 tr,block=pair();v0=text_json(BD/'report.json')['cases']['block_160']['cases']
 pathdata={v['source'][:2]:v for v in text_json(Path('05_bambu/blocks/mass_time.json'))['parts'].values()}
 pathdata['ref']=dict(g=100.,com=[0.,0.,17.],inertia=box_inertia(100.,tr.object))
 c=text_json(D3/'grip/pinion.json');limits={p:next(z for z in reversed(c) if z['pins']==p) for p in [1,2,4]}
 result={};standard=text_json(OUT/'trial_torque.json')['near_160']
 for code in ('ref','B1','B2'):
  t=tr if code=='ref' else block
  h=history(t,100);b=pathdata[code];prev=standard['100']['overall'] if code=='ref' else v0[code]['nominal']['peak_Nm']
  m=sliced(t,h,b)
  h25=history(t,25)
  flex,sag,err=deflect(t,h25,m,anchor('F'))
  extra=text_json(D3/'optional_camera_F.json')
  heavy=[]
  for r in extra:
   mult={'motor':60./55.,'wire':8./5.,'PETG':1.05}.get(r['kind'],1.)
   heavy.append(dict(r,g=r['g']*mult,inertia=A(r['inertia'])*mult))
  cam=sliced(t,h,b,cam=True);comb=sliced(t,h,b,cam=True,other=True)
  extra_flex,_,_=deflect(t,h25,m,heavy)
  torque=sliced(t,h,b,stream=True);tau=sliced(t,h,b,cam=True,stream=True)
  assert m['peak_Nm']<prev and comb['peak_Nm']<TRATED
  if code=='ref':
   actual=demand(t,h,100.)
   assert np.max(abs(actual['reserved']-torque))<1.e-7
   ref=trial.OUT;trial.OUT=FLAT;trial.traces(t,h,actual);trial.OUT=ref
   q0=h25['leader'];le=dict(h25,q=q0,nodes=batch(q0))
   hand=response.equilibrium(le['nodes'],anchor('L'));_,ld=response.linkcombine('L',le,anchor('L'),hand)
   teach=dict(max_balance_N=aggregate(hand['force']),max_balance_Nm=aggregate(hand['moment']),tip_deflection_mm=aggregate(ld))
   assert hand['residual'].max()<1.e-5
  assert len(h25['t'])==len(torque[::4])
  assert np.max(abs(h25['q']-h['q'][::4]))<1.e-6
  table(FLAT/(code+'_response.csv'),['s','on','J1','J2','J3','J4','J5','F_DX','F_DY','F_DZ','box_bottom_if_held_halfdeg','cam_max'],np.column_stack([h25['t'],h25['on'],torque[::4],sag,err,tau[::4].max(axis=1)]))
  gr=grip(t,h,m,limits)
  comparison={str(load):sliced(t,h,b,load)['peak_Nm'] for load in [50.,100.,110.,125.]}
  info=dict(nominal=m,reference_high_Nm=prev,change_fraction=m['peak_Nm']/prev-1,cam_Nm=cam['peak_Nm'],heavy_Nm=sliced(t,h,b,other=True)['peak_Nm'],
      cam_and_heavy_Nm=comb['peak_Nm'],grip=gr,loads=comparison,flex=flex,flex_with_cam_and_heavier_arm=extra_flex,
      pose_low=h['q'].min(axis=0),pose_high=h['q'].max(axis=0),velocity=np.max(np.abs(h['qd']),axis=0),acceleration=np.max(np.abs(h['qdd']),axis=0))
  result[code]=info
  print(code,prev,m['peak_Nm'],cam['peak_Nm'],comb['peak_Nm'],flex,flush=True)
 save_json(FLAT/'report.json',dict(hz=100,poses_hz=25,teaching=teach,cases=result,
  method='Upright low transfer above a clear planar table, no divider or platforms. Same R160 stations. Empty return still goes high. Sampling uses the original contact coefficients and torque reserves. The indicated 32 sign corners shift the five joints before composing the item transform. Then use the nominal beam flexure (translation plus small-angle rotation) on its corners. These are swing-only estimates, not proof at arbitrary settings. No servo, pad, contact or table compliance. Actual object weight, grip, power, errors, desk flatness and clearance require testing.'))
if __name__=='__main__' and 'report' in sys.argv:evaluate()
def errors(sides='FL'):
 # Swing only. Each arm has 32 joint-error sign combinations at nine yaw stations.
 # Independent extrema of the two Y bounds permit independent errors on each arm.
 for a in sides:
  tr=pair()[1];h=history(tr,25)
  q0=h['q'][np.flatnonzero(h['stage']==7)[0]]
  core=Scene(a); wire=Scene(a,wire=True)
  fix=fixtures(a);bank=read_bank(a,'d5')
  o=Item(tm.creation.box(extents=tr.object))
  paths=dict(fix)
  if a=='F':paths['sample']=o
  rows=[];start=time.time()
  for angle in np.linspace(-28.,28.,9):
   for err in list(product([-.5,.5],repeat=5))+[(0.,)*5]:
    q=q0.copy();q[0]=angle;q[:5]+=err
    cls,table_z,body=core.test(q)
    assert cls=='pass',(a,q,cls,table_z,body)
    fgap=body_gap(occupied(core.items[1:]),fix,12.)
    if a=='F':o.update(fk(q)[5]@GR0@tr.item)
    sp,g=store_wire(a,q,bank)
    lo,hi=bounds_meas(core,sp)
    v=precise(wire,q,bank,paths)
    gap=min(d for d,_ in v.values())
    assert min(fgap,g,gap)>.01,(a,q,fgap,g,gap)
    rows.append([angle,*err,*q,table_z,body,fgap,g,gap,lo[1],hi[1]])
   print('corner tests',a,angle,len(rows),'minimum',A(rows)[:,12:17].min(axis=0).round(4),'s',round(time.time()-start,1),flush=True)
  r=A(rows)
  head=['yaw','d1','d2','d3','d4','d5','q1','q2','q3','q4','q5','q6','table','nonadjacent_cap4','fixture_cap12','wire','wire_mesh_capsules_cap2','Ymin','Ymax']
  table(FLAT/('corner_'+a+'.csv'),head,rows)
  save_json(FLAT/('corner_'+a+'.json'),dict(tests=len(rows),notes='Unloaded leader grip or follower with full B block envelope. Rigid forward kinematics on nine yaw stations only. Adjacent joints have separate checks. No flexure in this collision sweep.',
            min_by_test=dict(zip(head[12:17],r[:,12:17].min(axis=0))),y_min=np.min(r[:,-2]),y_max=np.max(r[:,-1])))
 if all((FLAT/('corner_'+k+'.json')).is_file() for k in 'LF'):
  gap=text_json(FLAT/'corner_L.json')['y_min']+SEPARATION-text_json(FLAT/'corner_F.json')['y_max']
  assert gap>85.
  print('independent Y slab lower bound within yaw samples',gap)
if __name__=='__main__' and 'errors' in sys.argv:errors(sys.argv[2] if len(sys.argv)>2 else 'FL')
