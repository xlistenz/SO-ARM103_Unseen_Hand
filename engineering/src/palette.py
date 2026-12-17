"""Same material in three named Studio slots. Each plate consumes one colour only.
Check the installed Studio CLI for changed fields and reject any tool changes during deposition."""
from studio import *
TONES=['#9274CD','#51C7A6','#FA974F']
NAMES=['Violet','Mint','Orange']
def triple():
 c=default_settings()
 common=('nozzle_temperature','hot_plate_temp','eng_plate_temp','textured_plate_temp','cool_plate_temp','supertack_plate_temp','close_fan','activate_air_filtration','additional_','close_additional_fan','chamber_temp','complete_print_exhaust','cooling_','during_print_exhaust','enable_pressure','enable_overhang_bridge','fan_','first_x_layer','full_fan','impact_strength_z','ironing_fan','no_slow_down','overhang_fan','overhang_threshold','override_process','pre_start_fan','pressure_advance','reduce_fan','required_nozzle','slow_down_','temperature_vitrification','volumetric_speed_coefficients')
 for k,v in list(c.items()):
  if not isinstance(v,list) or not v:continue
  if k.startswith('filament_') or k.startswith(common):
   c[k]=v*3
 c['filament_colour']=TONES
 c['flush_volumes_matrix']=['0' if i==j else '280' for i in range(3) for j in range(3)]
 c['flush_volumes_vector']=['140']*6
 c['flush_into_support']='0'
 return c
def pilot(name='color1'):
 loc=TMP/name;loc.mkdir(exist_ok=True)
 plates=[]
 for j in range(3):
  q=tm.creation.box(extents=[16.2,21.5,2.5])
  items=[dict(name=x,mesh=q,xy=(100+48*k,128),settings=profile('fixed'),filament=j+1) for k,x in enumerate((NAMES[j]+'1',NAMES[j]+'2'))]
  plates.append((NAMES[j],items))
 save_json(loc/'centers.json',pack(loc/'input.3mf',plates,triple()))
 studio(loc,'input.3mf','saved.3mf',prefix='save')
 studio(loc,'saved.3mf','sliced.3mf',0)
 print('check',flush=True);auditcolor(loc)
def auditcolor(loc):
 import re
 def read(n):
  with zipfile.ZipFile(loc/n) as z:return json.loads(z.read('Metadata/project_settings.config'))
 c=read('input.3mf');e=read('saved.3mf');f=read('sliced.3mf')
 print('config diff',[(k,str(v)[:70],str(e.get(k))[:70])for k,v in c.items() if e.get(k)!=v])
 print('slice diff',[(k,str(v)[:64],str(f.get(k))[:64])for k,v in e.items() if f.get(k)!=v])
 print('results',str(text_json(loc/'check-result.json'))[:1300])
 with zipfile.ZipFile(loc/'sliced.3mf') as z:
  for j in (1,2,3):
   text=z.read('Metadata/plate_%d.gcode'%j).decode('utf8')
   print(j,re.findall('^T\\d+.*',text,re.M)[:18],re.findall('^; filament.*used.*',text,re.M)[:2],re.findall('^T\\d+.*',text[text.index('; CHANGE_LAYER'):],re.M)[:20])
if __name__=='__main__':pilot(sys.argv[1] if len(sys.argv)>1 else 'color1')
