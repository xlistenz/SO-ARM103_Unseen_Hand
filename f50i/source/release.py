"""Delivery layout. Copy only the verified editable projects. Never send jobs to a printer."""
from design import *
import shutil,zipfile,hashlib
from xml.etree import ElementTree as ET
from scipy.spatial import cKDTree
BASE_OUTPUT=(TMP/'release') if D.name=='source' else D/'work'/'release'
OUT=Path(os.environ.get('CAM_OUT',str(BASE_OUTPUT))).resolve()
JOB='snug_38'
RELEASE=[(JOB,'F50I_Orange_B201_X1C_PETG.3mf',[('F50I_Orange_B201_M2p5','combined','F50I_Orange_B201',R('x',-ANGLE))])]
def dest(s):
 q=OUT/s;q.mkdir(parents=True,exist_ok=True);return q
def filehash(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def cp(src,dst):
 assert str(Path(dst).resolve()).startswith(str(OUT))
 if not Path(dst).exists() or filehash(dst)!=filehash(src):shutil.copyfile(src,dst)
 assert filehash(src)==filehash(dst)
def xf(s):
 t=np.eye(4)
 if s:t[:3,:]=np.fromstring(s,sep=' ').reshape(4,3).T
 return t
def parse3(fpath):
 with zipfile.ZipFile(fpath) as z:
  assert not z.testzip()
  cfg=json.loads(z.read('Metadata/project_settings.config'))
  assert not any(f.endswith('gcode')for f in z.namelist())
  for key,val in [('curr_bed_type','Textured PEI Plate'),('printer_model','Bambu Lab X1 Carbon'),('printer_variant','0.4'),('filament_type',['PETG']),('wall_loops','5'),('enable_support','1'),('support_type','normal(auto)'),('support_style','snug'),('layer_height','0.16')]:
   assert cfg[key]==val,(key,cfg[key])
  meta=ET.fromstring(z.read('Metadata/model_settings.config'))
  lookup={o.get('id'):o.find("./metadata[@key='name']").get('value')for o in meta.findall('./object')}
  model=ET.fromstring(z.read('3D/3dmodel.model'))
  items=model.find('{*}build').findall('{*}item')
  build={i.get('objectid'):xf(i.get('transform')) for i in items}
  meshes={}
  for o in model.findall('./{*}resources/{*}object'):
   oid=o.get('id');name=lookup[oid]
   parts=o.findall('./{*}components/{*}component');assert len(parts)==1
   c=parts[0];path=next(v for k,v in c.attrib.items()if k.endswith('}path')).lstrip('/')
   data=ET.fromstring(z.read(path))
   ob=data.find("./{*}resources/{*}object[@id='"+c.get('objectid')+"']/{*}mesh")
   v=np.asarray([[float(w.get(x))for x in 'xyz']for w in ob.find('{*}vertices')])
   t=np.asarray([[int(w.get(x))for x in ['v1','v2','v3']]for w in ob.find('{*}triangles')])
   meshes[name]=tm.Trimesh(pts(build[oid]@xf(c.get('transform')),v),t,process=False)
  return cfg,meshes
def print_files():
 findings={}
 qa=dest('verification');mf=dest('print');d1=dest('cad');d2=dest('stl')
 for folder,project,rows in RELEASE:
  loc=TMP/folder; cfg,meshes=parse3(loc/'project.3mf')
  wt=j(loc/'weights.json');trace=j(loc/'paths_check.json')
  pl=wt['plates']['1'];assert pl['objects']==len(rows)==len(meshes);assert not pl['warnings']
  assert cfg['filament_colour']==['#FC913A']
  cp(loc/'project.3mf',mf/project)
  result=dict(file=project,studio_version='02.08.02.61',summary=pl,
   settings={k:cfg[k]for k in ('filament_colour','filament_type','printer_model','printer_variant','curr_bed_type','nozzle_temperature','textured_plate_temp','layer_height','initial_layer_print_height','wall_loops','top_shell_layers','bottom_shell_layers','sparse_infill_pattern','sparse_infill_density','enable_support','brim_type','bridge_speed','elefant_foot_compensation','filament_flow_ratio','filament_max_volumetric_speed')},parts={})
  for name,fn,title,rotate in rows:
   for prop in ['support_type','support_style','support_threshold_angle','support_top_z_distance','support_object_xy_distance','brim_width','support_interface_top_layers','support_remove_small_overhang']:
    result['settings'][prop]=cfg[prop]
   mesh=tri(TMP/(fn+'.stl')).apply_transform(rotate)
   mesh.apply_translation(np.r_[-mesh.bounds.mean(axis=0)[:2],-mesh.bounds[0,2]])
   mesh.export(str(d2/(title+'.stl')))
   stl=tri(d2/(title+'.stl'))
   assert stl.is_volume and stl.body_count==1
   cp(TMP/'F50I_seam.step',d1/(title+'.step'))
   pm=meshes[name]
   assert pm.is_volume and pm.body_count==1 and abs(pm.bounds[0,2])<.001
   sd=stl.vertices-stl.bounds.mean(0);md=pm.vertices-pm.bounds.mean(0)
   ha=max(cKDTree(sd).query(md)[0].max(),cKDTree(md).query(sd)[0].max())
   assert ha<.001,(name,ha)
   assert len(stl.faces)==len(pm.faces)
   union=j(TMP/'union_audit.json')
   a=union['original_mesh']
   assert union['checks']=={'stock_missing':0,'common':1} and a['nonadjacent_crossings']==0 and a['edge_incidence_two']
   assert union['partition_vs_reimport_pct']<.07 and max(x['maximum_mm'] for x in union['surface_check'])<.1
   v=trace[name];measures=wt['parts'][name]
   assert len(v['floating'])==len(v['weak'])==0
   result['parts'][name]=dict(cad_and_mesh=a,build_mm=stl.extents,project_bounds=pm.bounds,
        max_centered_difference_mm=ha,stl_to_3mf_relative_volume=abs(stl.volume/pm.volume-1.),deposit=measures,
        layer_check={k:v[k]for k in ['components','anchored','first','first_union_area_mm2','floating','weak','max_open_segment_by_feature']})
   print(name,len(pm.faces),f'{ha:.7f}',stl.extents.round(3),flush=True)
  findings[project]=result
 save(qa/'print.json',findings)
 return findings
if __name__=='__main__':print_files()
