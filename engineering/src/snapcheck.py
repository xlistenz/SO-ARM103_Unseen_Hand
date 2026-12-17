"""Snap-screen for the slide-in hoods. Full PETG linear elastic comparison of
bidirectional spreading at the lip during installation. Through-layer direction
is physical z on the hood. No claim of endurance from a static elastic model.
"""
from stress import *
from tets import shape
from packet import cachepath
from scipy.spatial import cKDTree
def snap(path,size,label,offset=.31):
 fp=Path(path)
 loc=DIR/(fp.stem+'_'+str(size)+'.npz')
 if not loc.exists() or loc.stat().st_mtime<fp.stat().st_mtime:shape(path,size)
 field=np.load(loc);p,t,v=field['xyz'],field['tet'],field['vol']
 x,y,z=p.T
 a=max(abs(x.max()),abs(x.min()))
 short=label.startswith('F04') or a<10.
 if label.startswith(('F04','F22')):a=7.35 if short else 16.27
 cx=0. if short else 9.5
 # Build normal becomes analysis Y. Retain a right handed frame.
 xp=p[:,[0,2,1]].copy();xp[:,2]*=-1.
 tip=(abs(abs(y)-(4.91-offset))<.005)&(z<=.882)&(z>=.628)&(abs(abs(x)-cx)<2.65)
 assert tip.sum()>5,(path,tip.sum())
 # Support only the outer crown at midwidth. One central YZ cross section is the x reference.
 roof=(z>7.929)&(abs(y)<.78)&(abs(x)<a+.001)
 fix=np.zeros_like(p,dtype=bool);fix[roof,1]=True
 fix[tip,2]=True
 # pin one point along X near each end of the top strip to control rigid translations
 j0=np.argmin(abs(x)+abs(z-7.93)*3+abs(y))
 fix[j0,0]=True
 assert roof.sum()>6
 values=np.zeros_like(p)
 values[tip,2]=-np.sign(y[tip])*offset
 K=ksolid(xp,t,np.ones(len(v)),v,orthogonal())
 free=np.where(~fix.ravel())[0]
 F=-(K@values.ravel())[free]
 KK=K[free,:][:,free]
 scale=1./np.sqrt(KK.diagonal());sc=sp.diags(scale)
 u=ldlsolve(sc@KK@sc,(F*scale)[:,None]).ravel()*scale
 values.ravel()[free]=u
 load=(K@values.ravel()).reshape(-1,3)
 # The imposed finite contact band creates reaction couples at the two edges of the lip.
 # Only their signed resultant does work when both lips move apart.
 force=-np.sum(load[tip,2]*np.sign(y[tip]))*.5
 assert abs(values.ravel()@load.ravel()*.5-force*offset)<.0001
 assert np.linalg.norm(load.ravel()[free])<1.e-5
 sig=recover(xp,t,values)
 mat=strengths(sig);pos=p[t].mean(axis=1)
 eps=sig@np.linalg.inv(orthogonal())
 # exclude only prescribed contact points (first 1.25 mm) for root screening
 r=(pos[:,2]>1.35)&(pos[:,2]<7.54)
 grade=safety_ratio(mat)
 patch,i=kernel_rank(pos[r],grade[r],v[r],.55)
 peak,j=kernel_rank(pos[r],abs(eps[r,1]),v[r],.55)
 full,j2=kernel_rank(pos[r],np.max(abs(eps[r,:3]),axis=1),v[r],.55)
 area=mat[r,1].max()
 out=dict(key=label,nodes=len(p),tetrahedra=len(t),h_mm=size,short=bool(short),width=2*a,deflection=offset,
          force_per_side_N=force,average_per_tab_N=force/(1 if short else 2),root_patch_mm=.55,
          peak_build_normal_stress_MPa=area,peak_build_strain=abs(eps[r,1]).max(),
          root_patch_utilization=patch,root_patch_capacity=1./patch,root_patch_xyz=pos[r][i],root_patch_build_strain=peak,
          peak_normal_strain_patch=full,top_percentile=quant(abs(eps[r,1]),v[r],[.95,.99,.999,.9999]),peak_build_xyz=pos[r][np.argmax(abs(eps[r,1]))],
          energy_Nmm=values.ravel()@K@values.ravel()*.5,overlap_at_patch_unity_mm=offset/patch)
 print(label,size,'per tab',round(out['average_per_tab_N'],3),'patch',round(patch,3),'build avg/max strain',round(peak*100,3),round(abs(eps[r,1]).max()*100,3),
     'max stress',round(area,1),'where',out['root_patch_xyz'].round(1),flush=True)
 return out
if __name__=='__main__':
 results=[]
 for size in [.64,.46,.33]:
  for k in ['F04','F22']:
   v=snap(cachepath('F','final')/(k+'.brep'),size,k+'_released',.21)
   results.append(v);gc.collect()
 save_json(D3/'snap_released.json',results)
