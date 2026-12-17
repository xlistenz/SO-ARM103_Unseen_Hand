"""Optional replacement plates. Choose the matching plate only after a coupon test.
No additional bought-in hardware; these plates are excluded from the two-arm totals.
"""
from inspect_studio import *
from gripper import jaw,rack,pinion,washer,frame,mesh
from channel import cover
from functools import lru_cache
import leaf,flower
from intersect3 import colliding
@lru_cache(None)
def replacement_jaw(d):return leaf.finger(jaw(d),'C')
def replacement_frame(d):return flower.frame(frame(d),'P')
ALT='UnseenHand_Fit_Options_X1C_PETG_v02.3mf'
VD=D5/'options'
def tests():
 # Same local datum and process as the corresponding primary plate.
 for tag,d in zip('ABC',[6.00,6.10,6.30]):
  yield ('V'+tag+'  F62 pair D%.1f'%d,[(f'V{tag}{i} - F62{i} D{d:.1f}',replacement_jaw(d),[90.+76.*j,128.],'-z','bearing',1,0,True) for j,i in enumerate('RL')])
 yield ('VD  F63 gap 0.15',[(f'VD{i} - F63{i} relief 0.085',rack(.085),[128.,150.-j*44.],'x','drive',0,0,False) for j,i in enumerate('RL')])
 for tag,d in zip('EF',[2.10,2.35]):
  yield ('V'+tag+'  F61 pin %.2f'%d,[(f'V{tag} - F61 key {d:.2f}',pinion(d),[128.,128.],'-z','drive',0,10,False)])
 for tag,d in zip('GH',[5.70,5.90]):
  yield ('V'+tag+'1 F60 boss %.2f'%d,[(f'V{tag}1 - F60 boss {d:.2f}',replacement_frame(d),[128.,128.],'z','bearing',1,0,True)])
  yield ('V'+tag+'2 F65 pair %.2f'%d,[(f'V{tag}2{i} - F65{i} boss {d:.2f}',washer(d),[110.+36*j,128.],'z','drive',0,0,False) for j,i in enumerate('RL')])
 for tag,hook in [('I',4.60),('J',4.75)]:
  row=[]
  for j,(mark,short) in enumerate([('bus',False),('bus',True),('cam',False),('cam',True)]):
   lab=mark.capitalize()+(' short' if short else ' long')
   row.append((f'V{tag}{j+1} - {lab} {4.91-hook:.2f}',cover(hook,mark,short),[94.+68.*(j%2),152.-48.*(j//2)],'-z','cover',0,0,False))
  yield ('V'+tag+'  Covers %.2f overlap'%(4.91-hook),row)
def inputfile(folder):
 plates=[];loc=Path('04_cad/STL_options');loc.mkdir(exist_ok=True,parents=True)
 for tag,v in tests():
  p=[]
  for key,shape,xy,axis,pr,sup,rot,fromplate in v:
   u=R('z',rot)@DIRS[axis]
   for tol,ang in ((.028,.15),(.016,.12),(.010,.105),(.008,.085)):
    m=mesh(shape,tol,ang).apply_transform(u)
    if m.is_volume and not len(colliding(m)):break
   assert m.is_volume and not len(colliding(m)) and shape.isValid() and len(shape.Solids())==1
   sp=Path('04_cad/STEP_options');sp.mkdir(exist_ok=True,parents=True)
   shape.exportStep(str(sp/(key+'.step')),write_pcurves=True,precision_mode=1)
   opts=dict(support_on_build_plate_only=1) if fromplate else {}
   if 'F62' in key:opts['wall_loops']=6
   mods=branch_settings('F60',u,opts) if 'F60 ' in key else []
   z=profile(pr,bool(sup),3. if 'F60 ' in key else 0.,**opts)
   p.append(dict(name=key,mesh=m,xy=xy,source=u,settings=z,zones=mods))
   out=m.copy();out.apply_translation(-np.r_[out.bounds.mean(axis=0)[:2],out.bounds[0,2]])
   out.export(str(loc/(key+'.stl')))
  plates.append((tag,p))
 plate_check(plates)
 centers=pack(folder/'input.3mf',plates,title='Unseen Hand | optional replacements after fitting only | PETG | v02')
 save_json(folder/'centers.json',centers)
 save_json(folder/'titles.json',[p for p,_ in plates])
def run(folder,stage='all'):
 folder.mkdir(exist_ok=True,parents=True);VD.mkdir(exist_ok=True,parents=True)
 if stage=='all':
  inputfile(folder)
  studio(folder,'input.3mf',ALT,prefix='save')
 if stage in ['all','slice']:studio(folder,ALT,'sliced.3mf',0)
 if stage in ['all','slice','audit']:audit(folder,'sliced.3mf',save_paths=True)
 titles=text_json(folder/'titles.json')
 check(folder,ALT,True,titles,(24,0),VD)
 slice_report(folder,True,ALT,VD,[4,5,6,8,10],categories=[('options_if_all',range(1,len(titles)+1))])
 shutil.copyfile(folder/ALT,VD/ALT)
 assert digest(folder/ALT)==digest(VD/ALT)
if __name__=='__main__':run(TMP/'fit_studio',sys.argv[1] if len(sys.argv)>1 else 'all')
