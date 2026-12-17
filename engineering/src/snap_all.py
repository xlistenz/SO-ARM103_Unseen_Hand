"""Full hood spreading model with the actual print normal of each Bambu object.
Reproduce elastic comparisons only. Mean applied motion is prescribed on each hook.
No friction/contact, creep or durability limit is inferred from a linear result.
"""
from stress import *
from tets import shape
from packet import cachepath
from studio import text_json,save_json
from pathlib import Path
import hashlib,sys,gc,json,os,shutil

BUS='03 04 22 23 32 33 42 43'.split()
CAM='05 13 24 25 34 35 41 52'.split()
ALL=['F'+s for s in BUS+CAM]+['L'+s for s in BUS]
DST=Path('03_analysis/snap_fitted')
def location(k,light=False):
 return TMP/'release_clips'/(k+'.brep') if light else cachepath(k[0],'final')/(k+'.brep')
def properties():
 p=TMP/os.environ.get('UH_ACTIVE_STUDIO','canopy_studio')/'centers.json'
 return {k.split(' ')[0]:v for k,v in text_json(p).items()}
def tetra(fp,label,size):
 thash=hashlib.sha256(fp.read_bytes()).hexdigest()
 base=label+'_'+thash[:10]
 d=TMP/'cup_tet';d.mkdir(exist_ok=True)
 named=d/(base+'.brep')
 loc=DIR/(base+'_'+str(size)+'.npz')
 if not loc.is_file():
  shutil.copyfile(fp,named)
  for i in range(4):
   try:shape(named,size,retry=i);break
   except Exception as e:
    if i==3:raise
    print('gmsh',i,e)
 return loc,thash

def run(k,size,light=False,zero=False):
 desc=properties()[k];normal=-np.array(desc['source'])[2,:3]
 if zero:normal=np.r_[0.,0.,1.]
 assert abs(normal[1])<1.e-9
 normal[1]=0.
 # local x,y,z -> (printing plane direction, printing normal, transverse direction)
 ez=np.array([0.,-1.,0.])
 U=np.vstack([np.cross(normal,ez),normal,ez])
 np.testing.assert_allclose(U@U.T,np.eye(3),atol=1e-10)
 assert abs(np.linalg.det(U)-1)<1e-10
 label=('J' if light else 'H')+k
 offset=.16 if light else .21
 key=label+('_zero' if zero else '')
 fn=DST/(key+'_'+str(size)+'.json')
 loc,thash=tetra(location(k,light),label,size)
 if fn.exists():
  prior=text_json(fn)
  if prior['hash']==thash and np.allclose(normal,prior['normal']):
   print(fn,'exists',flush=True);return
 field=np.load(loc);p,t,v=field['xyz'],field['tet'],field['vol']
 x,y,z=p.T;xp=p@U.T
 short=k[1:] in ('03','04','13','41','42','43')
 a,cx=(7.35,0.) if short else (16.27,9.5)
 tip=(abs(abs(y)-(4.91-offset))<.005)&(z<=.882)&(z>=.628)&(abs(abs(x)-cx)<2.65)
 tabs={}
 left=[0] if short else [-1,1]
 for side in [1,-1]:
  for start in left:
   hit=tip&((y*side)>0.)&(abs(x-start*cx)<2.65)
   assert hit.sum()>=4,(key,side,start,hit.sum())
   tabs[f'{side:+d}/{start:+d}']=hit
 assert np.array_equal(tip,sum(tabs.values()))
 roof=(z>7.929)&(abs(y)<.78)&(abs(x)<a+.001)
 assert roof.sum()>6
 fix=np.zeros_like(p,dtype=bool);fix[roof,2]=True;fix[tip,1]=True
 j0=np.argmin(abs(x)+abs(z-7.93)*3+abs(y));fix[j0,0]=True
 val=np.zeros_like(p)
 val[tip,1]=np.sign(y[tip])*offset
 # D is expressed in the material frame. Rotate *both* the element coordinates and
 # the force/displacement map; use supports in local hood axes, independent of tilt.
 rot=sp.kron(sp.eye(len(p)),sp.csr_matrix(U),format='csr')
 K0=ksolid(xp,t,np.ones(len(v)),v,orthogonal())
 K=(rot.T@K0@rot).tocsr()
 del rot,K0
 free=np.flatnonzero(~fix.ravel())
 F=-(K@val.ravel())[free];KK=K[free,:][:,free]
 scale=1./np.sqrt(KK.diagonal());sc=sp.diags(scale)
 val.ravel()[free]=ldlsolve(sc@KK@sc,(F*scale)[:,None]).ravel()*scale
 load=(K@val.ravel()).reshape(-1,3)
 reactions={n:float(np.sum(load[q,1]*np.sign(y[q]))) for n,q in tabs.items()}
 force=sum(reactions.values())*.5
 energy=val.ravel()@load.ravel()*.5
 residual=np.linalg.norm(load.ravel()[free])
 assert abs(energy-force*offset)<1.e-5 and residual<1.e-5
 del K,KK,sc
 sig=recover(xp,t,val@U.T)
 mat=strengths(sig);pos=p[t].mean(axis=1)
 # Exclude the contact nodes and central supporting strip. Report raw peaks as well as
 # volume-weighted moving mean maxima; the latter are approximate sampled estimates.
 r=(pos[:,2]>1.35)&(pos[:,2]<7.54)
 root=r&(abs(pos[:,0])<a+.15)
 grade=safety_ratio(mat)
 patch,i=kernel_rank(pos[r],grade[r],v[r],.55)
 local,j=kernel_rank(pos[root],grade[root],v[root],.55)
 raw=float(grade[r].max())
 qp=quant(grade[r],v[r],[.95,.99,.999,.9999])
 qraw=pos[r][np.argmax(grade[r])]
 result=dict(part=k,version='J' if light else 'H',nominal_mm=offset,short=short,hash=thash,normal=normal,bed_deg=np.rad2deg(np.arctan2(normal[0],normal[2])),
   h_mm=size,nodes=len(p),tets=len(t),volume_mm3=float(v.sum()),quality_sicn_min=float(field['quality'].min()),retry=int(field['retry']),
   roof_nodes=roof.sum(),tip_nodes=tip.sum(),patch_radius_mm=.55,tab_reactions_N=reactions,mean_tab_N=force/len(left),
   energy_Nmm=energy,free_residual_N=residual,root_only_util=local,root_only_xyz=pos[root][j],
   peak_patch_util=patch,peak_patch_xyz=pos[r][i],peak_unaveraged=raw,raw_xyz=qraw,percentiles=qp,
   layers_MPa_at_raw=mat[r][np.argmax(grade[r])],max_stress_MPa=mat[r].max(0),
   assumed_extra_0p08mm=patch*(offset+.08)/offset,offset_at_patch_one=offset/patch)
 if zero:
  ref=next(z for z in text_json('03_analysis/snap_released.json') if z['key'].startswith(k) and z['h_mm']==size)
  result['replica']=dict(prior=ref['average_per_tab_N'],prior_util=ref['root_patch_utilization'])
 print(key,size,round(result['mean_tab_N'],3),'N/tab, util',round(patch,3),'cell',round(raw,3),flush=True)
 save_json(fn,result)
if __name__=='__main__':
 DST.mkdir(parents=True,exist_ok=True)
 import warnings
 warnings.filterwarnings('ignore',category=DeprecationWarning)
 part=[j for j in sys.argv[2:] if not j.startswith('--')] or ALL
 for k in part:
  assert k in ALL
  run(k,float(sys.argv[1]),'--light' in sys.argv,'--zero' in sys.argv)
  gc.collect()
