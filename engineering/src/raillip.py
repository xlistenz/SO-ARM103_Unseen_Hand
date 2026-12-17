"""Quasistatic stress screen of the retaining lips on the F60 rod clip, using
the matching manufactured coupon Q05 and opposing opening loads. The displacements
of the two lips may differ; their difference is prescribed. No yield mechanism."""
from drive import *
def response(folder,h):
 fp=cachepath('Q','final')/'Q05.brep';p=DIR/('Q05_'+str(h)+'.npz')
 if not p.is_file() or p.stat().st_mtime<fp.stat().st_mtime:
  for retry in range(4):
   try:shape(fp,h,retry=retry);break
   except Exception:
    if retry==3:raise
 r=np.load(p)
 x,t,V=r['xyz'],r['tet'],r['vol']
 fixed=np.repeat((x[:,0]<54.01)[:,None],3,axis=1)
 surf=boundary(t,len(x))
 # Constrain the cut on the inside of the coupon. Test one guide rail at a time.
 X,Y,Z=x.T
 forces=[];tags=[]
 for sg in [-1,1]:
  unit=np.zeros_like(x)
  picks=[];u=Y-sg*16.
  for side in [-1.,1.]:
   contact=surf&(X>57.98)&(X<62.51)&(u*side>2.94)&(u*side<3.015)&(Z>11.67)&(Z<12.70)
   assert contact.any(),(sg,side)
   loadpatch(unit,contact,[0.,side,0.])
   picks.append(int(contact.sum()))
  forces.append(unit);tags.append([sg,picks])
 rho,vol=density(x,t,V,folder,'Q05 - Shaft clip',sigma=.82)
 cm=x[t].mean(1)
 output=[]
 for force,(sg,picks),(sig,disp,err) in zip(forces,tags,evaluate_load(x,t,V,'Q05',forces,fixed,rho**1.6)):
  op=(disp*force)[...,1]
  # The undeformed opening of this B-rep is 5.90 mm.
  mult=.10/op.sum()
  sig*=mult
  eps=sig@np.linalg.inv(orthogonal())
  near=(cm[:,2]>4.)&(abs(cm[:,1]-16.*sg)<6.35)&(cm[:,0]>54.50)
  useful=near&(abs(cm[:,2]-12.)>.83)
  field=screen(sig,cm,V*rho,near,.63);root=screen(sig,cm,V*rho,useful,.63)
  peak,j=kernel_rank(cm[near],np.max(abs(eps[near,:3]),axis=1),V[near]*rho[near],.63)
  rec=dict(rail_y=16.*sg,mesh=h,mesh_nodes=len(x),mesh_tets=len(t),density_g=vol*DENS,opening=.1,contact_nodes=picks,
     force_normal_each_lip_N=mult,lip_deflection_mm=[op[force[:,1]*side>0].sum()*mult for side in (-1.,1.)],
     elastic_work_Nmm=.05*mult,total=field,root=root,patch_max_strain=peak,estimate_gap_at_root_screen=.1/root['patch_ratio'])
  print(h,sg,round(mult,2),np.round(rec['lip_deflection_mm'],4),'strain',round(peak,4),'util',round(field['patch_ratio'],3),round(root['patch_ratio'],3),np.round(root['patch_point'],3),flush=True)
  output.append(rec)
 return output
if __name__=='__main__':
 f=TMP/sys.argv[1];reports=[]
 for h in [.94,.66,.48]:
  reports.extend(response(f,h))
  save_json(WG/'rail_clip.json',reports)
  gc.collect()
