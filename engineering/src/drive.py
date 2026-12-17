"""Tool mechanics, guide friction and load sharing. SI units except lengths (mm) and torque (N m).
Use a full-density longitudinal PETG pinion with printed Z as the weak axis.
Quasi-static small-strain model. Values are scenario screens, not controller current limits.
"""
from stress import *
from tets import shape
from packet import cachepath,GR0,read
from functools import lru_cache
from itertools import product
PR=18.*2.512/(2.*np.pi)
PA=np.deg2rad(20.)
WG=D3/'grip';WG.mkdir(parents=True,exist_ok=True)
def prepare(k,size):
 p=cachepath('F','final')/(k+'.brep');loc=DIR/(k+'_'+str(size)+'.npz')
 if not loc.exists() or p.stat().st_mtime>loc.stat().st_mtime:
  for i in range(4):
   try:shape(p,size,retry=i);break
   except Exception as e:
    if i==3:raise
    print(e,flush=True)
 q=np.load(loc)
 return q['xyz'],q['tet'],q['vol']
def to_material(x):
 # Permute (x,y,z) to (x,z,-y) with positive determinant.
 return A(x)[:,[0,2,1]]*np.array([1,1,-1])
def evaluate_load(x,t,V,k1,f,fix,mod):
 mat=to_material(x)
 K=ksolid(mat,t,mod,V,orthogonal())
 free=np.flatnonzero(~abs(to_material(fix).ravel()).astype(bool))
 Q=K[free,:][:,free]
 s=1./np.sqrt(Q.diagonal());S=sp.diags(s)
 loads=np.column_stack([to_material(v).ravel() for v in f])
 B=loads[free];U=np.zeros_like(loads)
 U[free]=ldlsolve(S@Q@S,B*s[:,None])*s[:,None]
 residual=np.linalg.norm((K@U-loads)[free],axis=0)/np.linalg.norm(B,axis=0)
 assert residual.max()<1.e-6,residual
 for i in range(len(f)):
  u=U[:,i].reshape(-1,3)
  sig=recover(mat,t,u)
  yield sig,u[:,[0,2,1]]*[1,-1,1],residual[i]
def screen(sig,cm,V,sel,r=.46):
 w=V[sel];a=cm[sel];v=strengths(sig[sel]);util=safety_ratio(v)
 g,j=kernel_rank(a,util,w,r)
 return dict(volume=w.sum(),max_plane_Z_shear_MPa=v.max(0),raw_ratio=util.max(),raw_point=a[util.argmax()],patch_mm=r,patch_ratio=g,patch_point=a[j],p999=quant(util,w,[.999])[0])
def boundary(t,n):
 # surface faces only
 b=np.concatenate([t[:,[0,1,2]],t[:,[1,2,3]],t[:,[0,1,3]],t[:,[0,2,3]]])
 f,count=np.unique(np.sort(b,axis=1),axis=0,return_counts=True)
 mask=np.zeros(n,bool);mask[f[count==1]]=True
 return mask
def loadpatch(f,sel,direction):
 assert sel.sum()>=3,sel.sum()
 f[sel]+=A(direction)/sel.sum()
def twist(wrench,xyz):
 return np.cross(xyz,wrench).sum(axis=0)
def pinion(meshsize=.44,data=None,lug=2.25,depth=1.96):
 x,t,V=prepare('F61',meshsize) if data is None else data
 X,Y,Z=x.T
 surf=boundary(t,len(x));u=np.arctan2(Y,X);rad=np.hypot(X,Y)
 clamp=(rad<1.825)&(Z>=-.001)&(Z<1.5)&surf
 mask=np.zeros(x.shape,dtype=bool)
 mask[clamp,:2]=True
 seat=(abs(Z)<.001)&(rad<8.81)
 mask[seat,2]=True
 # One loaded tooth on each rack, sharing the same tangential force (nominal 1 N per rack).
 # Surface band is the active pitch point, not an end-of-tooth impact.
 forces=[];reports=[]
 for n,pegs in [(4,[0.,90.,180.,270.]),(2,[0.,180.]),(1,[0.])]:
  load=np.zeros_like(x)
  for j in (0,np.pi):
   angle=(u-j+np.pi)%(2*np.pi)-np.pi
   ids=surf&(rad>PR-.27)&(rad<PR+.27)&(angle>.01)&(angle<.147)&(Z>=3.30)&(Z<=7.70)
   v=u[ids]
   a=np.angle(np.mean(np.exp(1j*v)))
   press=np.array([np.sin(a)-np.tan(PA)*np.cos(a),-np.cos(a)-np.tan(PA)*np.sin(a),0.])
   loadpatch(load,ids,press)
  # normalise exact nodal moment to two 1 N equivalent tangential forces
  load*=2.*PR/abs(twist(load,x)[2]);gear_torque=twist(load,x)[2]
  keys=np.zeros_like(load)
  for a in np.radians(pegs):
   rvec=A([np.cos(a),np.sin(a),0.]);tvec=A([-np.sin(a),np.cos(a),0.])
   dr=x[:,:]-7.*rvec
   # force from the tapped horn flank acts on the opposite tangential half
   ids=surf&(Z<=-.17)&(Z>=-depth+.22)&(np.hypot(dr[:,0],dr[:,1])<lug*.5+.025)&((dr@tvec)<-.50)
   loadpatch(keys,ids,tvec)
  keys*=-gear_torque/twist(keys,x)[2]
  assert abs(twist(load+keys,x)[2])<1.e-6
  forces.append(load+keys)
  reports.append(dict(size=meshsize,points=len(x),elements=len(t),pins=n,rack_force=1.,input_torque_Nmm=abs(gear_torque),unit_pin_N=np.linalg.norm(keys,axis=1).sum()/n))
 cm=x[t].mean(1);h=cm[:,2];rc=np.linalg.norm(cm[:,:2],axis=1)
 for rep,(sig,disp,err) in zip(reports,evaluate_load(x,t,V,'F61',forces,mask,np.ones(len(t)))):
  # exclude the traction application band for root-specific statistics
  for key,sel in [('lugs',(h<.65)&(h>-.94)&(rc>5.6)),('teeth',(h>2.2)&(rc>5.72)&(rc<6.77)),('web',(h>.38)&(rc>=2.1)&(rc<5.6)),('all',h>-10)]:
   rep[key]=screen(sig,cm,V,sel,.44)
  rep.update(disp_max_mm=np.linalg.norm(disp,axis=1).max(),residual=err)
  print('pinion',meshsize,rep['pins'],'pins, root-load screen',[(k,round(1./rep[k]['patch_ratio'],2),round(1./rep[k]['raw_ratio'],2)) for k in ['lugs','teeth','web','all']],flush=True)
 return reports
def jaw_response(folder,size):
 k='F62R'
 x,t,V=prepare(k,size);data=read('F')[k];Tg=inv(GR0)@data['tr']
 X=pts(Tg,x)
 name='F62R - Jaw R D6.2'
 rho,volume=density(x,t,V,folder,name,sigma=1.0)
 # Fix the guide bands only, treating the rail and locked rack as rigid.
 # These do not capture the clearance rotation or the bearing/thread compliance.
 rr=np.hypot(abs(x[:,0])-16,x[:,1])
 fixed=(rr<3.38)&(abs(x[:,2]-2)<7.93)
 surf=boundary(t,len(x))
 fixed&=surf
 assert fixed.sum()>15
 faces=surf&(X[:,0]<20.008)&(X[:,2]>49.)&(X[:,2]<76.)
 assert faces.sum()>15
 press=np.zeros_like(x);shear=press.copy()
 loadpatch(press,faces,Tg[:3,:3].T@[1.,0.,0.])
 loadpatch(shear,faces,Tg[:3,:3].T@[0.,0.,1.])
 fields=list(evaluate_load(x,t,V,k,[press,shear],np.repeat(fixed[:,None],3,axis=1),rho**1.6))
 cm=X[t].mean(1)
 report=[]
 for f in [2.,3.,5.]:
  sig=fields[0][0]*f+fields[1][0]*.50
  disp=(fields[0][1]*f+fields[1][1]*.50)@Tg[:3,:3].T
  face=disp[faces,0]
  result=dict(mesh_mm=size,points=len(x),elements=len(t),normal_force_N=f,shear_N=.5,fix_nodes=fixed.sum(),face_nodes=faces.sum(),
       deflection_normal_mean=face.mean(),deflection_normal_peak=abs(face).max(),width_compliance_mm=face.mean()*2.,
       variation_over_contact=np.ptp(face),max_displacement=np.linalg.norm(disp,axis=1).max(),nominal_g=volume*DENS,
       root=screen(sig,cm,rho*V,cm[:,2]>21.,.9),overall=screen(sig,cm,rho*V,cm[:,2]>-10.,.9))
  print(k,size,f,'N, surface motion',round(face.mean(),3),round(abs(face).max(),3),'root',round(1./result['root']['patch_ratio'],2),flush=True)
  report.append(result)
 return report
def loadcase(mu,rail,tip_offset,side_offset,mass=.100,acc=.10,eff=.82,service=1.5,arm=59.5,guide=14.):
 # Two faces resist sliding; a conservative additive budget allocates a torsional
 # load component to a finite friction patch, and allows unequal shear at the two jaws.
 # x offset is in mm across 40 mm, z/y offset is relative to grip patch centre.
 W=mass*(G+acc)*service
 N=W/(2*mu)*(1.+abs(side_offset)/20.+abs(tip_offset)/7.)
 # Free-body diagram of a moving jaw. Outward force at the fingertip and inward rack
 # force below the rods reinforce the same pitch moment. Opposed guide edge loads
 # generate sliding friction. Conservatively allow half the separating pressure on rails.
 sep=.5*np.tan(PA)
 den=1.-rail*(2.*9.7/guide+sep)
 if den<=0.:raise ValueError('possible wedging')
 P=(N*(1.+2.*rail*arm/guide)+rail*(W*.5+.18)+.13)/den
 nominal=2*PR*.001*P/eff
 return [mu,rail,tip_offset,side_offset,mass*1000,service,N,P,nominal,den,eff]
def cases_tool(s):
 rows=[]
 lookup={r['pins']:r for r in s}
 for mu,rail,off,w in product([.12,.18,.25,.30,.35,.40,.45,.5,.60],[.08,.12,.18,.25,.35],[0,3,7,15],[0,6,12]):
  k=loadcase(mu,rail,off,w)
  # Equivalent torque at the pinion expressed as a tangential load per rack.
  force=k[8]*1000/(2.*PR)
  for n in [4,2,1]:
   limits=lookup[n]
   cap=[1./(limits[key][m]*force) for key in ['lugs','teeth','web'] for m in ['patch_ratio','raw_ratio']]
   rows.append(k+[n,*cap])
 with (WG/'friction.csv').open('w',encoding='utf-8-sig',newline='') as f:
  out=csv.writer(f)
  out.writerow('mu_surface,mu_guide,offset_about_normal_mm,offset_across_gap_mm,payload_g,dynamic_factor,N_per_jaw,rack_force_N,shaft_torque_Nm,guide_denominator,efficiency,sharing_pins,lug_patch_factor,lug_point_factor,tooth_patch_factor,tooth_point_factor,web_patch_factor,web_point_factor'.split(','))
  out.writerows(rows)
if __name__=='__main__':
 if sys.argv[1]=='gear':
  results=[]
  for size in [.65,.47,.34,.27]:
   r=pinion(size);results+=r;cases_tool(r)
   save_json(WG/'pinion.json',results);gc.collect()
 elif sys.argv[1]=='jaw':
  results=[]
  for size in [1.45,1.,.75]:
   r=jaw_response(TMP/sys.argv[2],size);results+=r;save_json(WG/'jaw.json',results);gc.collect()
