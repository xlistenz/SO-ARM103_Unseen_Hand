"""FEA on the exact deposition paths extracted from the delivered editable project.
Run after generating reference bench7, tetrahedral meshes, the production slice and ledgers.
"""
from stress import *
import shutil,hashlib,json
SELECT={'F':('R2','R2'),'L':('R2','R2')}
LEVELS=[3.,2.,1.5,1.15]
ALPHAS={1.6:'_print',1.0:'_print10',2.0:'_print20'}
def prep(edition):
 original=TMP/edition
 allm=text_json(original/'centers.json')
 weights=text_json(original/'weights.json')['parts']
 targets,meta,grams={},{},{}
 folder=TMP/'asprinted'
 (folder/'paths').mkdir(exist_ok=True,parents=True)
 for a,scheme in SELECT.items():
  for n,label,p,s in zip(['20','30'],['Upper arm','Forearm'],['upper','fore'],scheme):
   target=a+n+'_'+s
   key=a+n+' - '+label
   targets[a+'_'+p+'_'+s]=target
   meta[target]=allm[key];grams[target]=weights[key]
   shutil.copyfile(original/'paths'/(key+'.npy'),folder/'paths'/(target+'.npy'))
 save_json(folder/'centers.json',meta)
 return folder,targets,grams
def solve_all(edition):
 folder,keys,weights=prep(edition)
 meta=text_json(folder/'centers.json')
 dig=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
 mats={j:[dig(folder/'paths'/(j+'.npy')),{k:meta[j][k] for k in ['source','bed_to_mesh']}] for j in keys.values()}
 for alpha,tag in ALPHAS.items():
  for size in LEVELS if alpha==1.6 else [1.5]:
   for key,part in keys.items():
    ref=hashlib.sha256(json.dumps([alpha,mats[part],dig(DIR/(key+'_'+str(float(size))+'.npz')),dig(Path(__file__).with_name('fea.py'))],sort_keys=True).encode()).hexdigest()
    save=FOLD/(key+'_'+str(float(size))+tag+'.json')
    rs=DIR/(key+'_'+str(float(size))+tag+'_res.npz')
    s=text_json(save) if save.exists() and rs.exists() else {}
    if s.get('deposition_mesh_solver_sha')!=ref:
     s=solve(key,size,folder,alpha,tag)
     s['deposition_mesh_solver_sha']=ref
     save_json(save,s)
    else:print('Validated deposition and mesh',key,size,tag,flush=True)
    assert abs(s['mass_g']-weights[part]['g'])<.002
    gc.collect()
def report(edition):
 folder,keys,weights=prep(edition)
 data={};rank=[];detail=[]
 for a,design in SELECT.items():
  ref=anchor(a)
  data[a]=dict(keys=design,reference={},sliced={},sensitivity={},loading=cases(a),screen_MPa=ALLOW)
  for alpha,tag in ALPHAS.items():
   for size in LEVELS if alpha==1.6 else [1.5]:
    study=evaluate(a,*design,ma=ref,weights=weights,size=size,tag=tag)
    if alpha==1.6:
     base=compare(a,'T',size=size,ma=ref,verbose=False)['TT']
     data[a]['reference'][size]=base
     data[a]['sliced'][size]=study
     study['ratios']={k:t['mm']/base['cases'][k]['mm'] for k,t in study['cases'].items()}
     study['mass_change']=study['grams']/base['grams']-1
     if size==3.:
      for k,j in [('TT',base),('R2R2',study)]:
       rank.append([a,k,j['grams'],100*j['mass_change'],j['peak'],100*(j['peak']/base['peak']-1.),100*(max(j['ratios'].values())-1),*j['ratios'].values()])
    else:data[a]['sensitivity'][alpha]=study
    print('ASSESS',a,design,size,alpha,round(study['grams'],3),round(study['peak'],3),flush=True)
    for case,sc in study['cases'].items():
     for i,k in enumerate(study['parts']):
      gr=sc['links'][i]
      z=assess(k,size,gr['load'],tag=tag,patch=True,details=False)
      gr['screen']=z
      detail.append([a,k,case,alpha,size,sc['mm'],np.linalg.norm(gr['delta']),z['rawFactor'],z['patchFactor'],*z['quantileFactors'],z['overRatio'],*z['stressMaxPlaneNormalShearMPa'],*z['patchPoint']])
     if size==1.15:print(case,round(sc['mm'],3),np.round([[j['screen'][k] for k in ('rawFactor','patchFactor')] for j in sc['links']],2).ravel(),flush=True)
    gc.collect()
  save_json(D3/('link_response_'+a+'.json'),data[a])
 for name,hdr,rows in [('pareto_3mm','arm,design,printed_links_g,mass_change_pct,largest_displacement_mm,change_in_largest_pct,worst_relative_change_pct,case1_ratio,case2_ratio,case3_ratio,case4_ratio,case5_ratio,case6_ratio',rank),('strength','arm,part,load,homogenization_exponent,mesh_mm,combined_TCP_mm,contribution_TCP_mm,min_point_factor,local_patch_factor,factor_p95,factor_p99,factor_p999,factor_p9999,over_threshold_fraction,max_inplane_MPa,max_build_MPa,max_shear_MPa,patch_x,patch_y,patch_z',detail)]:
  with (D3/(name+'.csv')).open('w',newline='',encoding='utf-8-sig') as f:
   w=csv.writer(f);w.writerow(hdr.split(','));w.writerows(rows)
if __name__=='__main__':
 ed=sys.argv[1] if len(sys.argv)>1 else 'final_studio'
 solve_all(ed)
 if '--solve-only' not in sys.argv:report(ed)
