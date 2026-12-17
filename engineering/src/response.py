"""Quasi-static displacement, operator equilibrium and support loads on the tested paths.
No motor commands. Compliance of joints, clamp, desk and unmodelled parts is not
included in the elastic link terms. Backlash is a separate geometric perturbation."""
from trial import *
from stiffness import frame,anchor
from packet import read
from scipy.spatial import ConvexHull
from shapely import MultiPoint,box as rectangle
from desk import CLAMP_X,CLAMP_Y,TABLE_EDGE
from functools import lru_cache
from itertools import product
def dot(a,b):return np.einsum('nij,nj->ni',a,b)
def at(g,x):
 if np.ndim(x)==1:return point(g,x)
 return g[:,:3,3]+dot(g[:,:3,:3],x)
@lru_cache(2)
def foot(arm):
 item=read(arm)[arm+'00'];v=pts(J[0]@item['tr'],item['mesh'].vertices)
 pads=v[v[:,2]<v[:,2].min()+.015,:2]
 plane=MultiPoint(pads).convex_hull.intersection(rectangle(TABLE_EDGE,-150.,150.,150.))
 hull=ConvexHull(np.array(plane.exterior.coords)[:-1])
 return np.array(plane.exterior.coords),hull.equations
def clamp(a,h,rows,hand,static_case=False):
 # Gravity and hand equilibrium. Basis vectors in world; moments in N.mm.
 poly,H=foot(a);count=len(h['q']);ns=h['nodes']
 fg=np.zeros((count,3));mg=fg.copy()
 for j,(g,r,I) in grouped(rows).items():
  f=np.array([0.,0.,-G*g*.001])
  fg+=f;mg+=np.cross(at(ns[j],r),f)
 if a=='L':
  r=at(ns[5],PALM);f=hand['force'];m=hand['moment']*1000.
  fg+=f;mg+=np.cross(r,f)+m
 else:
  f=np.zeros_like(fg);f[:,2]=-G*.1*h['on']
  fg+=f;mg+=np.cross(h['center'],f)
 den=-fg[:,2]
 if np.any(den<0):raise ValueError('net pull')
 total=np.column_stack([mg[:,1],-mg[:,0]])
 def solveplate(M,F,mu=.25):
  d=M@H[:,:2].T+F[:,None]*H[:,2]
  lever=-(H[:,:2]@[CLAMP_X,0.]+H[:,2])*2.
  assert lever.min()>0.
  need=np.maximum(0.,np.max(d/lever,axis=1))
  sliding=np.maximum(0.,.5*(np.linalg.norm(fg[:,:2],axis=1)/mu-F))
  return np.maximum(need,sliding)
 nominal=solveplate(total,den)
 disturbed=np.zeros_like(nominal)
 # Static overturning sensitivity to a separate horizontal 4 N perturbation.
 grip=at(ns[5],PALM if a=='L' else TCP)
 for j in range(16):
  unit=np.r_[np.cos(j*np.pi/8),np.sin(j*np.pi/8)]
  t2=total+4.*grip[:,2,None]*unit
  shear=np.maximum(0.,.5*(np.linalg.norm(fg[:,:2]+4.*unit,axis=1)/.25-den))
  disturbed=np.maximum(disturbed,np.maximum(solveplate(t2,den),shear))
 return dict(footprint_hull=poly,each_down_N_nominal=nominal.max(),max_4N_screen_each_N=disturbed.max(),
  pressure_proxy_MPa=disturbed.max()/197.50,peak_s=h['t'][nominal.argmax()],cop_min=np.min(total/den[:,None],axis=0),cop_max=np.max(total/den[:,None],axis=0),minimum_net_weight=den.min())
PALM=np.array([-56.,0.,-67.])
R_GRIP=.06
def equilibrium(ns,rows):
 # Find the lowest weighted norm of a palm force + couple that balances J1-J5.
 # The finger input J6 is excluded. Wrist radius for force/couple weighting is
 # 60 mm, not a prescribed hand position, electrical load or ergonomic rating.
 tau=gravity(ns,grouped(rows))
 rr=at(ns[5],PALM)
 axs=ns[1:6,:,:3,2].transpose(1,0,2)
 p=ns[1:6,:,:3,3].transpose(1,0,2)
 coef=np.concatenate([np.cross(axs,(rr[:,None,:]-p)*.001),axs*R_GRIP],axis=-1)
 w=dot(np.linalg.pinv(coef,rcond=1.e-7),tau)
 error=dot(coef,w)-tau
 return dict(force=w[:,:3],moment=w[:,3:]*R_GRIP,residual=np.max(abs(error),axis=1),unsupported=tau)
def linkcombine(a,h,rows,hand,item_g=100.):
 ns=h['nodes']
 pnt=at(ns[5],TCP if a=='F' else PALM)
 loads=grouped([r for r in rows if r['id'] not in [a+'20',a+'30']])
 full=grouped(rows)
 result=[];vectors=[]
 for n,k,c in [(2,'upper','R2'),(3,'fore','R2')]:
  model=a+'_'+k+'_'+c
  info=text_json(D3/'fea'/(model+'_1.15_print.json'))
  A0=ns[n]@frame(k);rt=A0[:,:3,:3].transpose(0,2,1)
  port=at(A0,info['constraints']['port'])
  F=np.zeros_like(port);M=np.zeros_like(port)
  for j,(g,r,I) in {**full,n:loads[n]}.items():
   if j<n:continue
   z=np.array([0.,0.,-G*g*.001]);F+=z;M+=np.cross(at(ns[j],r)-port,z)
  if a=='F':
   z=np.zeros_like(port);z[:,2]=-G*(float(item_g)*.001)*h['on'];F+=z;M+=np.cross(h['center']-port,z)
  elif hand is not None:F+=hand['force'];M+=hand['moment']*1000.+np.cross(pnt-port,hand['force'])
  u=np.column_stack([dot(rt,F),dot(rt,M),rt[:,:,2]*-1.])
  v=u@A(info['C']).T
  r=A0[:,:3,:3]
  part=dot(r,v[:,:3])+np.cross(dot(r,v[:,3:]),pnt-port)
  result.append(dict(model=model,wrench=u,delta=part));vectors.append(part)
 return result,sum(vectors)
def errorbox(ns,deg=.5):
 # 32 sign corners. This is the full catalogued backlash as a possible one-direction
 # perturbation, not a statistical bound on a servo or on a leader/follower mismatch.
 # Reconstruct relative transforms with local post-rotations.
 base=at(ns[5],TCP)
 rel=np.linalg.inv(ns[:5])@ns[1:6]
 worst=np.zeros(len(base));worstz=worst.copy()
 for combo in product([deg,-deg],repeat=5):
  z=ns[0]
  for t,b in zip(rel,combo):z=z@t@R('z',b)
  e=at(z,TCP)-base
  worst=np.maximum(worst,np.linalg.norm(e,axis=1));worstz=np.maximum(worstz,abs(e[:,2]))
 return worst,worstz
def brief(y,h):
 i=np.argmax(y)
 return dict(peak=y[i],t=h['t'][i],phase=h['stage_names'][h['stage'][i]],q=h['q'][i])
def run():
 out={}
 loadmax={}
 for tr in testset():
  h=history(tr,25);ns=h['nodes'];f=anchor('F');l=anchor('L')
  lh=dict(h,q=h['leader'],nodes=batch(h['leader']))
  hand=equilibrium(lh['nodes'],l)
  F,detail=linkcombine('F',h,f,None)
  L,teach=linkcombine('L',lh,l,hand)
  _,ll=linkcombine('L',lh,l,None)
  err,z=errorbox(ns);n=h['t'].size
  norms=lambda m:np.linalg.norm(m,axis=1)
  table(OUT/(tr.name+'_response.csv'),['s','carried','F_DX_mm','F_DY_mm','F_DZ_mm','L_DX_mm','L_DY_mm','L_DZ_mm','palm_Fx','palm_Fy','palm_Fz','palm_Mx_Nm','palm_My_Nm','palm_Mz_Nm','pos_sensitivity_mm','Z_sensitivity_mm'],np.column_stack([h['t'],h['on'],detail,teach,hand['force'],hand['moment'],err,z]))
  low=h['tip'][:,2]+detail[:,2]
  summary=dict(follower=brief(norms(detail),h),follower_z_mm=brief(-detail[:,2],h),min_tip_Z_mm_after_link_sag=low.min(),pose_sensitivity=brief(err,h),Z_sensitivity=brief(z,h),
    worst_perturbed_Z_plus_sag_mm=(low-z).min(),leader_held=brief(norms(teach),lh),leader_unbalanced=brief(norms(ll),lh),
    balance_N=brief(norms(hand['force']),lh),balance_M_Nm=brief(norms(hand['moment']),lh),support_residual_Nm=hand['residual'].max(),
    base_F=clamp('F',h,f,None),base_L=clamp('L',lh,l,hand),base_L_free=clamp('L',lh,l,dict(force=np.zeros_like(teach),moment=np.zeros_like(teach))))
  for m in F+L:
   j=norms(m['delta']).argmax()
   data=dict(test=tr.name,deflection=norms(m['delta'])[j],t=h['t'][j],load=m['wrench'][j])
   if data['deflection']>loadmax.get(m['model'],{}).get('deflection',-1.):loadmax[m['model']]=data
  assert summary['support_residual_Nm']<.00001
  print(tr.name,'tip',round(summary['follower']['peak'],2),'z clearance - sag - halfdeg',round((low-z).min(),2),'hand',round(summary['balance_N']['peak'],2),round(summary['balance_M_Nm']['peak'],3),'clamp',np.round([summary[k]['max_4N_screen_each_N'] for k in ['base_F','base_L','base_L_free']],2),flush=True)
  out[tr.name]=summary
 from stress import assess
 for model,data in loadmax.items():
  data['section']=assess(model,1.15,data['load'],tag='_print')
 save_json(OUT/'path_response.json',dict(model='25 Hz. Linear 1.15 mm condensed link FEA. Quasi-static link-only motion of tip relative to rigid solution. No servo compliance. Leader palm at J5 (-56,0,-67) with a minimum-norm balancing wrench, 60 mm equivalent arm, ideal frictionless J1-5. Base pressure at COP inside table-clipped footprint, two equal hold-down forces, mu=.25; no yaw-slip resistance certified. Clamp model assumes 197.5 mm² bearing pad. Separate + / -0.5 degree per F positioning axis sensitivity in 32 combinations. Stress check is at peak per-link displacement, not all stress peaks.',max_motion_sections=loadmax,scenarios=out))
if __name__=='__main__':run()
