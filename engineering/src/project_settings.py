"""Extract the actual, post-Studio values saved in each editable project.
Object overrides are merged with the project solely for reading process inputs.
No command is sent to any machine. A field in the file need not be active.
"""
import csv,io,json,zipfile,hashlib
from xml.etree import ElementTree as ET
from pathlib import Path
ROOT=Path('05_bambu')
def extract(folder):
 from edition import current
 f=current(folder)
 stamp=hashlib.sha256(f.read_bytes()).hexdigest()
 rec=json.loads((folder/'roundtrip.json').read_bytes())
 assert rec['project_sha256']==stamp and rec['save']==rec['reopen_and_slice']==0
 with zipfile.ZipFile(f) as z:
  settings=json.loads(z.read('Metadata/project_settings.config'))
  model=ET.fromstring(z.read('Metadata/model_settings.config'))
 obs={};zones={};slots={}
 for o in model.findall('object'):
  m={a.get('key'):a.get('value') for a in o.findall('metadata') if a.get('key') not in ['face_count','name','extruder'] and a.get('key') in settings}
  label=o.find('metadata[@key="name"]').get('value')
  obs[label]=m
  slots[label]=int(o.find('metadata[@key="extruder"]').get('value'))
  zones[label]=[{a.get('key'):a.get('value') for a in r.findall('metadata')} for r in o.findall('part') if r.get('subtype')=='modifier_part']
 report={'filename':f.name,'sha256':stamp,'project':settings,'per_object_overrides':obs,'material_slot':slots,'local_modifiers':zones}
 def export(name):
  path=folder/name
  with path.open('w',encoding='utf-8',newline='\n') as fp:json.dump(report,fp,ensure_ascii=False,indent=1)
 export('saved_parameters.json')
 with (folder/'zones.csv').open('w',encoding='utf-8-sig',newline='') as fp:
  w=csv.writer(fp);w.writerow(['part','slot','colour','modifier','walls','infill','pattern','matrix_local_mm'])
  for name,items in zones.items():
   for item in items:
    slot=slots[name]
    w.writerow([name,slot,settings['filament_colour'][slot-1],item['name'],item['wall_loops'],item['sparse_infill_density'],item.get('sparse_infill_pattern',obs[name].get('sparse_infill_pattern')),item['matrix']])
 rr=list(csv.DictReader((folder/'parts.csv').open(encoding='utf-8-sig')))
 keys=['outer_wall_speed','inner_wall_speed','top_surface_speed','outer_wall_acceleration','small_perimeter_speed','initial_layer_speed','initial_layer_line_width','wall_generator','brim_type','brim_width','brim_object_gap','support_top_z_distance','support_bottom_z_distance','support_object_xy_distance','support_on_build_plate_only','elefant_foot_compensation','xy_hole_compensation','xy_contour_compensation']
 with (folder/'process_by_part.csv').open('w',encoding='utf-8-sig',newline='') as fp:
  w=csv.writer(fp);w.writerow(['plate','part','height','walls','base','top','infill','pattern','enable_support','seam','slot','filament_colour',*keys])
  assert len(obs)==len(rr)
  for r in sorted(rr,key=lambda x:(int(x['index']),x['name'])):
   obj=obs[r['name']]
   def get(k):
    v=obj.get(k,settings.get(k))
    return v[0] if isinstance(v,list) else str(v).split(',')[0]
   for k,n in [('wall_loops','walls'),('bottom_shell_layers','bottom_layers'),('top_shell_layers','top_layers'),('enable_support','support'),('seam_position','seam'),('brim_type','brim'),('sparse_infill_density','infill'),('sparse_infill_pattern','pattern')]:
    assert str(get(k))==str(r[n]),(k,n,get(k),r[n])
   assert abs(float(get('layer_height'))-float(r['layer_height']))<1.e-5
   w.writerow([r[k] for k in ['index','name','layer_height','walls','bottom_layers','top_layers','infill','pattern','support','seam']]+[slots[r['name']],settings['filament_colour'][slots[r['name']]-1]]+[get(k) for k in keys])
 print(folder,len(rr),'parts',len(settings),'settings',sum(len(v) for v in obs.values()),'overrides')
if __name__=='__main__':
 for i in [ROOT,ROOT/'tools',ROOT/'options',ROOT/'blocks',ROOT/'bench']:extract(i)
