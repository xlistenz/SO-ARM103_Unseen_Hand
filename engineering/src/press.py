"""Comparative Bambu Studio runs, each only in a private temporary project.
These files are engineering experiments and must not be used as production plates."""
from printaxis import *
from studio import *
from extrusion import audit
from pathlib import Path
import sys
def meshfile(key):
 z=np.load(TMP/'cages'/(key+'.tri.npz'))
 m=tm.Trimesh(z['V'],z['F'],process=False)
 assert m.is_volume and m.body_count==1
 return m
def trial(key,variants):
 m=meshfile(key)
 print(key,select(m),flush=True)
 out=TMP/('try_'+key+'_'+''.join(variants));out.mkdir(exist_ok=True)
 k=key[:3]
 ax={'20':'y','30':'-y','51':'-y','60':'-z','62':'-z','00':'y','10':'y'}[key[1:3]]
 group='load' if k[0]=='F' else 'leader'
 if k=='L51':group='load'
 if k=='L60':group='trigger'
 if k=='F62':group='bearing'
 if k=='F60':group='bearing';ax='z'
 if key[1:3]=='00':group='fixed';ax='y'
 if key[1:3]=='10':group='load';ax='x'
 a0=profile(group,True);walls=int(a0['wall_loops'])
 rotations={'P0':ax,'P1':ax[1:] if len(ax)>1 else '-'+ax,'SIDE':'-z' if ax[-1]=='y' else 'y'}
 plates=[]
 for code in variants:
  u=DIRS[rotations.get(code,ax)]
  mods={}
  if code=='P2':mods.update(wall_loops=walls+1)
  if code=='P3':mods.update(wall_loops=walls+2)
  if code=='P4':mods.update(layer_height=.16,top_shell_layers=7,bottom_shell_layers=7,outer_wall_speed='33,33',inner_wall_speed='54,54')
  if code=='P5':mods.update(support_threshold_angle=39,support_top_z_distance=.22,outer_wall_speed='35,35',inner_wall_speed='54,54',outer_wall_acceleration='900,900')
  if code=='P6':mods.update(support_type='tree(auto)',support_style='organic',support_threshold_angle=36,support_top_z_distance=.24)
  if code=='P7':mods.update(support_type='tree(auto)',support_style='tree_slim',support_threshold_angle=35,support_top_z_distance=.24)
  if code=='P8':mods.update(support_on_build_plate_only=1,support_threshold_angle=38)
  if code=='P9':mods.update(support_threshold_angle=27,support_interface_top_layers=2,support_object_xy_distance=.45)
  if code=='P10':mods.update(sparse_infill_density='40%',wall_loops=walls+1)
  if code=='P11':mods.update(sparse_infill_density='32%',wall_loops=4)
  if code=='P12':mods.update(layer_height=.20,wall_loops=5,top_shell_layers=5,bottom_shell_layers=5)
  if code=='P13':mods.update(sparse_infill_density='22%',wall_loops=6,top_shell_layers=7)
  if code=='P14':mods.update(sparse_infill_density='25%',wall_loops=4,top_shell_layers=8)
  if code=='P15':mods.update(sparse_infill_density='25%',wall_loops=5,top_shell_layers=7)
  if code=='P16':mods.update(sparse_infill_density='20%',wall_loops=7,top_shell_layers=6)
  if code=='P17':mods.update(sparse_infill_density='25%',wall_loops=5,bottom_shell_layers=5,top_shell_layers=5,layer_height=.18)
  if code=='P18':mods.update(sparse_infill_density='25%',wall_loops=5,sparse_infill_pattern='cubic')
  if code=='S6':mods.update(support_on_build_plate_only=1,support_threshold_angle=39,wall_loops=6,outer_wall_speed='34,34',inner_wall_speed='56,56',outer_wall_acceleration='900,900')
  if code=='S5':mods.update(support_on_build_plate_only=1,support_threshold_angle=39,wall_loops=5,outer_wall_speed='34,34',inner_wall_speed='56,56',outer_wall_acceleration='900,900')
  if code=='S7':mods.update(support_on_build_plate_only=1,support_threshold_angle=39,wall_loops=7,outer_wall_speed='34,34',inner_wall_speed='56,56',outer_wall_acceleration='900,900')
  if code=='ZUP':u=DIRS['z']
  if code=='ZTR':u=DIRS['z'];mods.update(support_type='tree(auto)',support_style='organic',support_threshold_angle=38,support_top_z_distance=.24)
  if code=='DOWN':u=DIRS['-x']
  if code=='LITE':mods.update(wall_loops=max(3,walls-1),sparse_infill_density='20%')
  if k=='L51':mods.update(sparse_infill_density='20%')
  if k=='F62' and code not in ('P5','P6','P7'):mods.update(support_on_build_plate_only=1)
  if k=='F60' and code not in ('P5','P6'):mods.update(support_on_build_plate_only=1)
  if k=='F60' or k[1:]=='00':mods['brim']=3.
  nm=key+'_'+code
  local=[]
  if code.startswith('Z') and code not in ('ZUP','ZTR'):
   import regions
   local=regions.zones(k,u,code);mods.update(regions.process(k,code))
  plates.append((nm,[dict(name=nm,mesh=m.copy().apply_transform(u),xy=(128.,128.),settings=profile(group,True,**mods),source=u,zones=local)]))
 save_json(out/'centers.json',pack(out/'input.3mf',plates,title='UH01 v02 | Experimental controls'))
 studio(out,'input.3mf','saved.3mf',prefix='save')
 studio(out,'saved.3mf','sliced.3mf',0)
 study=audit(out,'sliced.3mf',save_paths=True)
 for n,rec in study['parts'].items():
  print(n,round(rec['g'],2),round(rec['extra_g'],2),rec['layers'],flush=True)
 return out
if __name__=='__main__':trial(sys.argv[1],sys.argv[2:] or ['P0','P1','P2','P3','P4','P5'])
