"""Editable Bambu Studio 3MF builder and installed-CLI round trip.
The editable project has no print job embedded. The verification archive stays in scratch space.
Authoring uses the user's Generic PETG X1 Carbon 0.4 defaults as a starting point.
"""
from pathlib import Path
from xml.sax.saxutils import escape,quoteattr
import xml.etree.ElementTree as ET
import os,subprocess,json,uuid,math,hashlib,zipfile,time,sys
import numpy as np
import trimesh as tm
from frames import TMP,T,R
BAMBU=Path(os.environ.get('BAMBU_CLI',r'C:\Program Files\Bambu Studio\bambu-studio.exe'))
SOURCE=Path('01_inputs/X1C_PETG.json')
def text_json(p):return json.loads(Path(p).read_text(encoding='utf8'))
def save_json(p,x):Path(p).write_text(json.dumps(x,ensure_ascii=False,indent=2,default=lambda v:v.tolist() if isinstance(v,np.ndarray) else (v.item() if isinstance(v,np.generic) else str(v))),encoding='utf8')
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def update(c,**opts):
 for k,v in opts.items():
  assert k in c,k
  if isinstance(c[k],list) and not isinstance(v,list):
   c[k]=[str(v)]*len(c[k])
  else:c[k]=v if isinstance(v,list) else str(v)
def default_settings():
 c=text_json(SOURCE)
 assert c['filament_settings_id']==['Generic PETG'] and c['printer_model']=='Bambu Lab X1 Carbon'
 assert c['printer_variant']=='0.4' and c['curr_bed_type']=='Textured PEI Plate'
 update(c,default_filament_profile='Generic PETG',filament_colour='#278D85',filament_type='PETG',filament_vendor='Generic',
        nozzle_temperature=255,nozzle_temperature_initial_layer=255,textured_plate_temp=70,textured_plate_temp_initial_layer=70,
        filament_max_volumetric_speed=10,filament_flow_ratio=.95,filament_density=1.27,filament_diameter=1.75,filament_ids='GFG99',
        close_fan_the_first_x_layers=3,fan_min_speed=35,fan_max_speed=75,fan_cooling_layer_time=30,slow_down_layer_time=14,
        slow_down_min_speed=12,overhang_fan_speed=85,additional_cooling_fan_speed=0,
        retraction_length=.8,retraction_speed=30,deretraction_speed=30,wipe=1,wipe_distance=2,
        print_sequence='by layer',wall_generator='arachne',wall_loops=5,top_shell_layers=6,bottom_shell_layers=6,top_shell_thickness=1.2,bottom_shell_thickness=1.2,
        sparse_infill_density='30%',sparse_infill_pattern='gyroid',infill_wall_overlap='15%',elefant_foot_compensation=.14,initial_layer_print_height=.20,
        xy_hole_compensation=0,xy_contour_compensation=0,layer_height=.20,initial_layer_line_width=.46,line_width=.42,
        outer_wall_line_width=.42,inner_wall_line_width=.45,initial_layer_speed=25,initial_layer_infill_speed=38,small_perimeter_threshold=12,
        small_perimeter_speed='50%',outer_wall_speed=44,inner_wall_speed=73,sparse_infill_speed=90,internal_solid_infill_speed=73,top_surface_speed=36,
        seam_position='aligned',seam_placement_away_from_overhangs=1,enable_overhang_speed=1,
        overhang_1_4_speed=34,overhang_2_4_speed=26,overhang_3_4_speed=18,overhang_4_4_speed=12,bridge_speed=22,filament_bridge_speed=22,bridge_flow=.95,
        default_acceleration=3800,outer_wall_acceleration=1300,inner_wall_acceleration=2800,initial_layer_acceleration=500,top_surface_acceleration=1300,travel_acceleration=6500,
        enable_arc_fitting=0,resolution=.008,enable_prime_tower=0,enable_support=0,support_type='normal(auto)',support_style='snug',support_top_z_distance=.24,
        support_bottom_z_distance=.24,support_object_xy_distance=.38,support_interface_top_layers=3,support_interface_bottom_layers=2,support_threshold_angle=32,
        support_base_pattern_spacing=2.35,support_interface_spacing=.42,support_on_build_plate_only=0,brim_type='no_brim',brim_object_gap=.16,brim_width=4)
 return c
def profile(group='load',support=False,brim=0,**overrides):
 # explicit object overrides. Speeds and accelerations are vectors for recent Studio versions.
 h,n,t,p=dict(
   leader=(.20,4,5,20),load=(.20,5,6,30),bearing=(.16,5,6,30),drive=(.12,4,6,100),
   fixed=(.20,4,6,20),cover=(.16,3,5,20),heavy=(.20,5,6,40),trigger=(.20,5,6,32)
 )[group]
 d=dict(layer_height=h,wall_loops=n,top_shell_layers=t,bottom_shell_layers=t,top_shell_thickness=round(h*t,2),
        bottom_shell_thickness=round(h*t,2),sparse_infill_pattern='zig-zag' if p==100 else 'gyroid',sparse_infill_density=f'{p}%',
        enable_support=int(support),brim_type='outer_only' if brim else 'no_brim',brim_width=brim or 4)
 if group in ['bearing','cover','drive']:
  speed=dict(bearing=32,drive=23,cover=35)[group]
  d.update(outer_wall_speed=f'{speed},{speed}',inner_wall_speed=f'{speed+14},{speed+14}',top_surface_speed='26,26',outer_wall_acceleration='900,900',
           support_top_z_distance=.24,support_bottom_z_distance=.24)
 if group=='drive':d.update(internal_solid_infill_speed='36,36',sparse_infill_speed='36,36',seam_position='back',initial_layer_speed='18,18')
 d.update(overrides)
 return {k:str(v) for k,v in d.items()}
def uid(key):return str(uuid.uuid5(uuid.NAMESPACE_URL,'urn:uh:mech:'+str(key)))
def matstr(m):return ' '.join('%.10g'%x if abs(x)>1e-10 else '0' for x in m.T[:,:3].ravel())
I='1 0 0 0 1 0 0 0 1 0 0 0'
I4='1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1'
XML='<?xml version="1.0" encoding="UTF-8"?>\n'
MOD='<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p">\n'
REL='<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
RELTYPE='http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel'
TYPES=XML+'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n'+''.join(f'<Default Extension="{k}" ContentType="{v}"/>\n' for k,v in [('rels','application/vnd.openxmlformats-package.relationships+xml'),('model','application/vnd.ms-package.3dmanufacturing-3dmodel+xml'),('png','image/png'),('gcode','text/x.gcode'),('config','application/octet-stream')])+'</Types>'
def metadata(k,v):return f'<metadata key="{k}" value={quoteattr(str(v))}/>\n'
def pack_array(a,pat):return ''.join(pat%tuple(row) for row in a)
def model_piece(id,m):
 return (XML+MOD+'<metadata name="BambuStudio:3mfVersion">1</metadata>\n<resources>\n'
  +f'<object id="{id}" p:UUID="{uid("vol"+str(id))}" type="model">\n<mesh>\n<vertices>\n'
  +pack_array(m.vertices,'<vertex x="%.9g" y="%.9g" z="%.9g"/>\n')
  +'</vertices>\n<triangles>\n'+pack_array(m.faces,'<triangle v1="%d" v2="%d" v3="%d"/>\n')
  +'</triangles>\n</mesh>\n</object>\n</resources>\n<build/>\n</model>\n')
def origin(j,n):
 col=math.ceil(math.sqrt(n))
 return np.array([(j%col)*307.2,-(j//col)*307.2,0.])
def center_mesh(m):
 m=m.copy()
 offset=m.bounds.mean(axis=0)
 m.apply_translation(-offset)
 return m,offset
def pack(out,plates,config=None,title='Unseen Hand | SO-101x102 | PETG | v02H',version='02.08.02.61',compress=3):
 """Each plate is (label, list of {name,mesh,xy,settings,pose?}); 'pose' maps mesh coordinates into the assembly."""
 config=default_settings() if config is None else config
 config['wipe_tower_x']=['170']*len(plates);config['wipe_tower_y']=['203']*len(plates)
 ver='BambuStudio-'+version
 data=dict(Application=ver,Title=title,Designer='Unseen Hand',CreationDate='2026-12-16',Description='SO101 / SO102 fit prototype. X1C 0.4 / Generic PETG / Textured PEI. Start with 00A and 00B. One filament per plate.')
 data['BambuStudio:3mfVersion']=1
 top=XML+MOD+''.join(f'<metadata name="{k}">{escape(str(v))}</metadata>\n' for k,v in data.items())+'<resources>\n'
 build=f'<build p:UUID="{uid("build")}">\n'
 rel=XML+REL
 model=XML+'<config>\n';bed='';assembly='<assemble>\n'
 poses={};slot=0
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=compress,allowZip64=True) as z:
  for j,(label,items) in enumerate(plates):
   base=origin(j,len(plates));bed+='<plate>\n'+metadata('plater_id',j+1)+metadata('plater_name',label)+metadata('locked','false')+metadata('filament_map_mode','Auto For Flush')+metadata('filament_maps','1')+metadata('filament_volume_maps','0')
   for item in items:
    name=item['name'];assert name not in poses,name
    slot+=1;oid=2*slot;vid=oid-1
    m,offset=center_mesh(item['mesh'])
    assert m.is_volume and np.isfinite(m.vertices).all(),name
    file=f'3D/Objects/object_{oid}.model'
    z.writestr(file,model_piece(vid,m))
    parts=f'<component p:path="/{file}" objectid="{vid}" p:UUID="{uid("component"+str(oid))}" transform="{I}"/>'
    extra_parts='';assembly_mods='';review_mods=[]
    for no,zone in enumerate(item.get('zones',()),1):
     assert zone.get('kind','modifier_part') in ('modifier_part','support_enforcer','support_blocker')
     zid=slot*1000+no
     mz,pos=center_mesh(zone['mesh']);shift=pos-offset
     assert mz.is_volume and np.isfinite(mz.vertices).all()
     filez=f'3D/Objects/object_{zid}.model'
     z.writestr(filez,model_piece(zid,mz))
     rel+=f'<Relationship Target="/{filez}" Id="rel-{slot}-{no}" Type="{RELTYPE}"/>\n'
     tx=matstr(T(shift))
     parts+=f'<component p:path="/{filez}" objectid="{zid}" p:UUID="{uid("zone"+str(zid))}" transform="{tx}"/>'
     subtype=zone.get('kind','modifier_part')
     fields={k:str(v) for k,v in zone.get('fields',{}).items()}
     assert not (set(fields)-set(config))
     extra_parts+=f'<part id="{zid}" subtype="{subtype}" uuid="{uid("zpart"+str(zid))}">\n'+metadata('name',zone['label'])+metadata('matrix',I4)
     extra_parts+=''.join(metadata(k,v) for k,v in fields.items())
     extra_parts+=f'<mesh_stat face_count="{len(mz.faces)}" edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/></part>\n'
     assembly_mods+=f'<assemble_item object_id="{oid}" volume_id="{no}" transform="{tx}"/>\n'
     review_mods.append(dict(name=zone['label'],type=subtype,fields=fields,bounds=zone['mesh'].bounds,xyz=shift))
    top+=f'<object id="{oid}" p:UUID="{uid(oid)}" type="model"><components>{parts}</components></object>\n'
    t=T(*(base+np.r_[item['xy'],-m.bounds[0,2]]))
    tt=item.get('pose')
    assembly_pose=(tt@T(offset)) if tt is not None else t
    build+=f'<item objectid="{oid}" p:UUID="{uid("item"+str(oid))}" transform="{matstr(t)}" printable="1"/>\n'
    rel+=f'<Relationship Target="/{file}" Id="rel-{slot}" Type="{RELTYPE}"/>\n'
    settings=item['settings']
    assert not (set(settings)-set(config)),set(settings)-set(config)
    material=int(item.get('filament',1))
    assert 1<=material<=len(config['filament_colour'])
    model+=f'<object id="{oid}">\n'+metadata('name',name)+metadata('extruder',material)+''.join(metadata(k,v) for k,v in settings.items())+f'<metadata face_count="{len(m.faces)}"/>\n'
    model+=f'<part id="{vid}" subtype="normal_part" uuid="{uid("part"+str(vid))}">\n'+metadata('name',name)+metadata('matrix',I4)
    model+=metadata('source_file',name+'.stl')+metadata('source_object_id',0)+metadata('source_volume_id',0)
    model+=''.join(metadata('source_offset_'+axis,'%.10g'%v) for axis,v in zip('xyz',offset))
    model+=f'<mesh_stat face_count="{len(m.faces)}" edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/></part>\n'+extra_parts+'</object>\n'
    bed+='<model_instance>\n'+metadata('object_id',oid)+metadata('instance_id',0)+metadata('identify_id',100+slot)+'</model_instance>\n'
    assembly+=f'<assemble_item object_id="{oid}" instance_id="0" transform="{matstr(assembly_pose)}" offset="0 0 0"/>\n<assemble_item object_id="{oid}" volume_id="0" transform="{I}"/>\n'
    assembly+=assembly_mods
    poses[name]=dict(plate=j+1,bed_to_mesh=offset-t[:3,3]+base,xy=item['xy'],box=m.bounds+t[:3,3]-base,oid=oid,source=item.get('source'),config=settings,zones=review_mods,filament=material)
   bed+='</plate>\n'
  z.writestr('3D/3dmodel.model',top+'</resources>\n'+build+'</build>\n</model>\n')
  z.writestr('3D/_rels/3dmodel.model.rels',rel+'</Relationships>')
  z.writestr('[Content_Types].xml',TYPES)
  z.writestr('Metadata/model_settings.config',model+bed+assembly+'</assemble>\n</config>')
  z.writestr('Metadata/project_settings.config',json.dumps(config,ensure_ascii=False,indent=2))
  z.writestr('_rels/.rels',XML+REL+f'<Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="{RELTYPE}"/></Relationships>')
 return poses
def studio(folder,src,dst,slice_index=None,prefix='check',extra=None,timeout=3600):
 # Windows sometimes aborts the CLI during startup (0xC0000005), with
 # no result.json. Clear the stale *result reference* on each attempt and
 # require both a normal return code and the new export. Preserve failed logs.
 for attempt in range(3):
  try:return studio_once(folder,src,dst,slice_index,prefix,extra,timeout)
  except RuntimeError as err:
   if attempt==2 or not getattr(err,'transient',False):raise
   import shutil
   log=folder/(prefix+'.log')
   if log.is_file():shutil.copyfile(log,folder/(prefix+'-retry'+str(attempt+1)+'.log'))
   time.sleep(2.5*(attempt+1))
def studio_once(folder,src,dst,slice_index=None,prefix='check',extra=None,timeout=3600):
 folder=Path(folder).resolve();folder.mkdir(exist_ok=True,parents=True)
 old=folder/'result.json'
 if old.is_file():old.replace(folder/(prefix+'-previous-result.json'))
 log=folder/(prefix+'.log')
 cmd=[str(BAMBU),'--arrange','0','--debug','2']
 if slice_index is not None:cmd+=['--slice',str(slice_index)]
 if extra:cmd+=extra
 cmd+=['--export-3mf',dst,src]
 print('STUDIO',folder.name,*cmd[1:],flush=True)
 tick=time.time()
 with log.open('wb') as f:
  proc=subprocess.run(cmd,cwd=folder,stdout=f,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0),timeout=timeout)
 result=text_json(old) if old.exists() else {}
 save_json(folder/(prefix+'-result.json'),result)
 print('return',proc.returncode,'time',round(time.time()-tick,2),result.get('error_string'),flush=True)
 if proc.returncode!=0 or result.get('return_code',0)!=0 or not (folder/dst).is_file():
  err=RuntimeError(str(result)[:500]+str(log))
  err.transient=(proc.returncode&0xffffffff)==0xc0000005
  raise err
 if slice_index is not None:
  for p in result['sliced_plates']:print(p['id'],len(p['objects']),p['total_predication'],p['filaments'][0]['total_used_g'],p['warning_message'],flush=True)
 return result
if __name__=='__main__':
 folder=TMP/'pilot';folder.mkdir(exist_ok=True)
 ps=[]
 for j,g in enumerate(('load','leader','drive','cover','bearing','heavy')):
  m=tm.creation.annulus(r_min=4,r_max=10,height=8)
  ps.append((str(j)+' '+g,[dict(name='fit-'+g,mesh=m,xy=(80,151),settings=profile(g,False,4 if j==1 else 0))]))
 save_json(folder/'centers.json',pack(folder/'input.3mf',ps))
 studio(folder,'input.3mf','saved.3mf',prefix='save')
 studio(folder,'saved.3mf','sliced.3mf',0)
