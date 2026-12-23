"""Independent linear flexibility comparison, tetrahedral mesh of final CAD.
Unit force probes with PETG elastic screening values. Excludes joint play.
"""
from mechanics import *
from carrier_specs import *
def run_case(key,h):
 obj=np.load(TMP/'tet'/(key+'_'+str(h)+'.npz'))
 xyz,tet,v=[obj[s]for s in ['xyz','tet','vol']]
 Gxyz=xyz.copy()
 xyz=pts(inv(CAM),Gxyz)
 Dn=unit_moduli()
 x,y,z=xyz.T
 normal=np.isclose(z,FACE)
 masks=[]
 for px,py in screw_centres():
  d=np.hypot(x-px,y-py)
  m=(d>1.58)&(d<=2.45)&normal
  assert m.sum()>5
  masks.append(m)
 whole=key.startswith('combined')
 fixed=(Gxyz[:,2]<-61.795) if whole else (Gxyz[:,1]<37.36)
 assert fixed.sum()>20
 K=stiff(xyz,tet,v,Dn)
 L=[];ff=[]
 for ns in [2,4]:
  for k in [0,1,2]:
   f=np.zeros_like(xyz)
   for m in masks[:ns]:f[m,k]=1./(ns*m.sum())
   L.append(str(ns)+'_'+'UVN'[k]);ff.append(f.ravel())
 w=np.zeros_like(xyz)
 q=normal&(abs(x)<3.8)&(y>7.5)&(y<9.27)
 assert q.sum()>7
 w[q,2]=1/q.sum()
 L.append('port_service_N');ff.append(w.ravel())
 for k in [0,1,2]:
  f=np.zeros_like(xyz)
  for m in masks[2:]:f[m,k]=1./(2*m.sum())
  L.append('2B_'+'UVN'[k]);ff.append(f.ravel())
 # Applied resultant offset 18 mm ahead of landing centre. Equal and opposite
 # normal forces reproduce bending moments on the diagonal contact pair
 # only for the tangential direction parallel to the active diagonal.
 f=np.zeros_like(xyz);sep=np.linalg.norm(xyz[masks[1]].mean(0)-xyz[masks[0]].mean(0))
 assert abs(sep-np.sqrt(2)*28)<1.0
 d=xyz[masks[1]].mean(0)-xyz[masks[0]].mean(0);d=d/sep
 for i,m in enumerate(masks[:2]):
  f[m]=(.5*d+np.array([0.,0.,(1.-2*i)*18./sep]))/m.sum()
 L.append('diagonal_tangent_offset_18mm');ff.append(f.ravel())
 F=np.stack(ff,axis=1);sol,err=solve(K,F,fixed)
 summary=dict(key=key,h=h,units='mm N MPa',bounds=('Original wrist-facing contact plane Z=-61.8 in G.' if whole else 'F50 crossbar band G.Y <=37.35, extension only.')+' Post forces distributed over ring-shaped lands. Each case a single 1 N resultant, last has an 18 mm offset. Screw tightening, mass, play, slip, material strength and fatigue excluded.',coordinates='U V in plane. N outward. Printed normal = +N.',E_UV=1300.,E_N=920.,G_UN_VN=325.,nu=.32,weights='Each stress vector contains volume-weighted p95, p99, p99.9 and raw maximum',nodes=len(xyz),tets=len(tet),volume=v.sum(),quality_min=obj['quality'].min(),max_relative_residual=err,contact_nodes=[int(a.sum()) for a in masks],fixed_nodes=int(fixed.sum()),cases={})
 for k,n in enumerate(L):
  s,work,ef=stress(sol[:,k],xyz,tet,v,Dn)
  delta=F[:,k]@sol[:,k]
  s.update(mean_1N_displacement_mm=delta,energy_residual=abs(work/delta-1))
  assert s['energy_residual']<1e-5 and err<1.e-6
  summary['cases'][n]=s
 print(key,h,len(xyz),'resid',err,'um',np.round([1000*v['mean_1N_displacement_mm'] for v in summary['cases'].values()],3),flush=True)
 np.savez_compressed(TMP/'tet'/(key+'_'+str(h)+'_principal.npz'),xyz=xyz,dN=sol[:,2].reshape(-1,3),fixed=fixed)
 save(TMP/'tet'/(key+'_'+str(h)+'.json'),summary)
 return summary
if __name__=='__main__':
 with threadpool_limits(limits=1):
  all_cases={}
  for spec in sys.argv[1:]:
   n,h=spec.split(':');all_cases[spec]=run_case(n,float(h));gc.collect()
 save(TMP/'flexibility.json',all_cases)
