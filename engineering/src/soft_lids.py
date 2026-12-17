"""24 fit alternatives J(L|F)nn. The seated profile and free shroud are unchanged.
Only the two or four inside triangular retaining tips retreat by 0.05 mm.
The three supplementary plates match the colours, print axes and layer settings in the parent.
Run only after authoring the primary project. No transfer to printer.
"""
from inspect_studio import *
import shade, snap_all, islands, project_settings
from intersect3 import colliding
from palette import triple
from geom import cq,solid,mesh
from channel import cover
from pathlib import Path
import gc

FOLDER=TMP/'release_clips'
DEST=D5/'lids'
DIR_STP=Path('04_cad/STEP_lids')
DIR_STL=Path('04_cad/STL_lids')
ALT='UnseenHand_Hidden_Lids_J016_X1C_PETG_v02H.3mf'
NAMES=['J-L Violet - gentle locks','J-F Mint - gentle locks','J-C Orange - camera outlet']
def from_brep(path):return cq.Shape.importBrep(str(path))
def build_one(k,show):
 k0=k[1:]
 short=k0 in shade.SHORT
 main=from_brep(snap_all.location(k))
 assert main.isValid() and len(main.Solids())==1
 trial=cover(hook=4.75,mark='cam' if k0 in shade.CAMIDS else 'bus',short=short)
 s=solid(trial.fuse(*[shade.wing(k,d) for d in shade.pattern(k)]).clean())
 assert s.isValid() and len(s.Solids())==1
 base=snap_all.location(k,True)
 s.exportBrep(str(base))
 sc=from_brep(base)
 # The B-spline free extensions can introduce a few thousandths of a cubic millimetre
 # of quadrature error; compare the exact profile difference to the solid cut independently.
 delta=(.49*.5+.25+.32*.5)*.05*5.24*(2 if short else 4)
 removed=main.cut(sc)
 added=sc.cut(main)
 vr=sum(x.Volume() for x in removed.Solids())
 va=sum(x.Volume() for x in added.Solids())
 assert abs(vr-delta)<.0001 and va<1.e-6 and len(removed.Solids())==(2 if short else 4),(k,vr,va,delta)
 assert all(max(m.BoundingBox().zmax,0.)<1.201 for m in removed.Solids())
 title='J'+k+' - '+show.split(' - ')[1]+' 0.16'
 stp=DIR_STP/(title+'.step')
 sc.exportStep(str(stp),write_pcurves=True,precision_mode=1)
 back=cq.importers.importStep(str(stp)).val()
 assert back.isValid() and len(back.Solids())==1 and abs(back.Volume()-sc.Volume())<.025,(k,sc.Volume(),back.Volume())
 for tol,ang in ((.018,.12),(.014,.10),(.01,.09),(.008,.075)):
  poly=mesh(sc,tol,ang)
  if poly.is_volume and not len(colliding(poly)):break
 assert poly.is_volume and not len(colliding(poly)) and abs(poly.volume/sc.Volume()-1)<.0025
 rec=dict(parent=k,code='J'+k,protrusions=len(removed.Solids()),removed_mm3=vr,added_mm3=va,calculated_removal_mm3=delta,
   volume_mm3=sc.Volume(),from_step_mm3=back.Volume(),from_triangulation_mm3=poly.volume,faces=len(poly.faces),
   parent_brep_digest=digest(snap_all.location(k)),new_brep_digest=digest(base),step_digest=digest(stp))
 return title,poly,rec

def prepare(folder):
 for d in [FOLDER,DEST,DIR_STL,DIR_STP,folder]:d.mkdir(parents=True,exist_ok=True)
 props=snap_all.properties()
 main=text_json(TMP/os.environ.get('UH_ACTIVE_STUDIO','canopy_studio')/'centers.json')
 labels={n.split(' - ')[0]:n for n in main}
 plates=[(x,[]) for x in NAMES];data=[]
 for k in [key for key in props if key in snap_all.ALL]:
  info=props[k]
  title,poly,rec=build_one(k,labels[k])
  u=np.array(info['source'])
  m=poly.apply_transform(u)
  out=m.copy();out.apply_translation(-np.r_[out.bounds.mean(axis=0)[:2],out.bounds[0,2]])
  out.export(str(DIR_STL/(title+'.stl')))
  j=int(info['filament'])
  assert 1<=j<=3
  assert not info['zones']
  plates[j-1][1].append(dict(name=title,mesh=m,xy=info['xy'] if j!=3 else [128.,128.],source=u,
                           settings=info['config'],filament=j))
  rec.update(plate=j,normal=u[2,:3],stl_digest=digest(DIR_STL/(title+'.stl')))
  data.append(rec)
  print(title,len(m.faces),round(rec['removed_mm3'],5),'mm^3',flush=True);gc.collect()
 assert len(data)==len(snap_all.ALL)==24
 assert [len(a) for _,a in plates]==[8,15,1]
 save_json(DEST/'cad_checked.json',data)
 plate_check(plates)
 poses=pack(folder/'input.3mf',plates,triple(),title='Unseen Hand | optional full covers | 0.16 overlap after fit test | v02H')
 save_json(folder/'centers.json',poses)
def run(folder,stage='all'):
 if stage in ['all','model']:prepare(folder)
 if stage=='model':return
 if stage in ['all','save']:studio(folder,'input.3mf',ALT,prefix='save')
 if stage in ['all','save','slice']:studio(folder,ALT,'sliced.3mf',0)
 if stage in ['all','save','slice','audit']:audit(folder,'sliced.3mf',save_paths=True)
 check(folder,ALT,True,NAMES,(24,0),DEST)
 slice_report(folder,True,ALT,DEST,[],categories=[('lids_if_all',[1,2,3])])
 shutil.copyfile(folder/ALT,DEST/ALT)
 assert digest(folder/ALT)==digest(DEST/ALT)
 project_settings.extract(DEST)
 islands.D5=DEST;islands.review(folder)
 z=text_json(DEST/'islands.json')
 assert len(z)==24 and not any(x['floating'] for x in z.values())
if __name__=='__main__':run(TMP/'low_latch_studio',sys.argv[1] if len(sys.argv)>1 else 'all')
