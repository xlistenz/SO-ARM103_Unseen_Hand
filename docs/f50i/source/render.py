"""Cycles studio lighting on the exported engineering geometry and an illustrative camera."""
import bpy,sys,json,math,os,time
from pathlib import Path
from mathutils import Vector,Matrix
import numpy as np
root=Path(__file__).resolve().parent
tmp=Path(os.environ.get('CAM_TMP',str(root/'work')))
display=tmp/'display'
meta=json.loads((display/'geometry.json').read_bytes());CAM=np.array(meta['camera'])
TILT=CAM[:3,1];OPTIC=CAM[:3,2]
out=tmp/'renders';out.mkdir(exist_ok=True)
def xy(hex):
 rgb=[int(hex[i:i+2],16)/255 for i in (0,2,4)]
 return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in rgb)+(1.,)
def init():
 global s
 bpy.ops.wm.read_factory_settings(use_empty=True)
 s=bpy.context.scene;s.unit_settings.system='METRIC'
 s.render.engine='CYCLES';s.cycles.samples=int(os.getenv('SAMPLES','18'))
 s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.038
 s.cycles.max_bounces=6;s.cycles.diffuse_bounces=3;s.cycles.glossy_bounces=3;s.cycles.use_denoising=True
 s.render.threads_mode='FIXED';s.render.threads=3
 if os.getenv('GPU','OPTIX')=='OPTIX':
  try:
   s.cycles.denoiser='OPTIX'
   s.cycles.denoising_use_gpu=True
  except Exception as err:print(err)
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.film_transparent=False
 s.render.resolution_percentage=100
 s.render.image_settings.color_depth='8'
 s.world=bpy.data.worlds.new('Loft');s.world.use_nodes=True
 bg=s.world.node_tree.nodes.get('Background')
 bg.inputs[0].default_value=xy('e8edf7');bg.inputs[1].default_value=.56
 path=s.world.node_tree.nodes.new('ShaderNodeLightPath')
 camera_bg=s.world.node_tree.nodes.new('ShaderNodeBackground')
 camera_bg.inputs[0].default_value=xy('f6f6f4');camera_bg.inputs[1].default_value=1.64
 mixed=s.world.node_tree.nodes.new('ShaderNodeMixShader');link=s.world.node_tree.links.new
 link(path.outputs['Is Camera Ray'],mixed.inputs[0]);link(bg.outputs[0],mixed.inputs[1]);link(camera_bg.outputs[0],mixed.inputs[2])
 link(mixed.outputs[0],s.world.node_tree.nodes.get('World Output').inputs[0])
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
 s.view_settings.exposure=-.10
 try:
  pref=bpy.context.preferences.addons['cycles'].preferences
  gpu=os.getenv('GPU','OPTIX')
  if gpu!='CPU':
   pref.compute_device_type=gpu;pref.get_devices()
   for d in pref.devices:d.use=d.type==gpu
   if any(d.use for d in pref.devices):s.cycles.device='GPU'
 except Exception as ex:print(ex)
palette={
 'brass':('dc9e44',.235,.82),'red':('d51d31',.33,.03),'orange':('ff6813',.32,.025),'servo':('20232a',.37,.13),'aluminium':('d1d4db',.29,.86),
 'chip':('242426',.44,.06),'gold':('e3ac50',.28,.68),'glass':('093152',.085,.67),'steel':('b3c0c9',.22,.94),
 'steelDark':('70757e',.24,.9),'graphite':('22262f',.31,.38),'pcb':('151923',.32,.24),'tin':('adb0b6',.29,.75),
 'trace':('4e4944',.40,.44),'black':('101319',.27,.2),'iris':('050611',.20,.37),
 'led':('f5c188',.26,.1),'wire':('191d26',.39,.08),'grey':('b9c1c7',.44,.065),'floor':('e3e5e7',.63,.0),
 'mark':('00b296',.22,.16)}
def materials():
 mats={}
 for k,(h,r,m) in palette.items():
  mat=bpy.data.materials.new(k);mat.use_nodes=True
  q=mat.node_tree.nodes.get('Principled BSDF')
  q.inputs['Base Color'].default_value=xy(h);q.inputs['Roughness'].default_value=r;q.inputs['Metallic'].default_value=m
  if k=='glass':
   q.inputs['Coat Weight'].default_value=.95;q.inputs['Coat Roughness'].default_value=.08
  if k in ('orange','red','grey'):
   q.inputs['Coat Weight'].default_value=.10;q.inputs['Coat Roughness'].default_value=.34
   # Very fine surface texture. Does not displace vertices.
   noise=mat.node_tree.nodes.new('ShaderNodeTexNoise')
   noise.inputs['Scale'].default_value=5.5;noise.inputs['Detail'].default_value=2.
   bump=mat.node_tree.nodes.new('ShaderNodeBump')
   tex=mat.node_tree.nodes.new('ShaderNodeTexCoord')
   bump.inputs['Strength'].default_value=.14;bump.inputs['Distance'].default_value=.028
   mat.node_tree.links.new(tex.outputs['Object'],noise.inputs['Vector'])
   mat.node_tree.links.new(noise.outputs['Fac'],bump.inputs['Height'])
   mat.node_tree.links.new(bump.outputs['Normal'],q.inputs['Normal'])
  mats[k]=mat
 return mats
def object3d(key,mat):
 data=np.load(display/(key+'.npz'))
 v=np.array(data['v']);f=np.array(data['f'])
 mesh=bpy.data.meshes.new(key)
 mesh.vertices.add(len(v));mesh.vertices.foreach_set('co',v.ravel())
 mesh.loops.add(f.size);mesh.loops.foreach_set('vertex_index',f.ravel())
 mesh.polygons.add(len(f));mesh.polygons.foreach_set('loop_start',np.arange(len(f),dtype='i4')*3)
 mesh.update(calc_edges=True)
 mesh.polygons.foreach_set('use_smooth',np.ones(len(f),dtype='bool'))
 mesh.set_sharp_from_angle(angle=math.radians(33.))
 ob=bpy.data.objects.new(key,mesh);mesh.materials.append(mat)
 s.collection.objects.link(ob)
 # Accurate tessellation is already smooth on the PETG bodies.
 return ob
def light(p,target,watts,size,color,rect=0):
 d=bpy.data.lights.new('Panel',type='AREA')
 d.energy=watts;d.shape='DISK' if not rect else 'RECTANGLE';d.size=size
 if rect:d.size_y=rect
 d.color=xy(color)[:3]
 o=bpy.data.objects.new('Area',d);s.collection.objects.link(o);o.location=p
 o.rotation_euler=Vector(Vector(target)-Vector(p)).to_track_quat('-Z','Y').to_euler()
 return o
def unit(v):return v/np.linalg.norm(v)
def view_setup(tag):
 # axes in the gripper frame, +Y up, +Z forward
 mapping={
  'hero':((.91,.31,.96),[0,1,0],1.58,.875,'built',46.),
  'grip':((-.74,.17,.95),[0,1,0],1.36,.865,'built',64.),
  'context':((1,.35,.82),[0,1,0],1.64,.875,'whole',48.),
  'detail':((.9,-.125,1.),[0,1,0],1.1,.87,'mount',40.),
  'mounted':((.70,.04,1.),[0,1,0],1.25,.87,'body',40.),
  'side':((1.,0.,0.),[0,1,0],1.38,.878,'built',50.),
  'wide_side':((1.,0.,0.),[0,1,0],1.865,.854,'built',50.),
  'wire':((-.82,.44,-.97),[0,1,0],1.04,.845,'wire',40.),
  'access':((-.32,.76,-.78),TILT,1.05,.855,'access',40.),
  'standoffs':((1.,.05,.50),TILT,1.75,.875,'standoffs',40.),
  'explode':((1.,-.10,.54),[0,1,0],1.57,.89,'standoffs',40.),
  'column':((.64,-.23,.93),[0,1,0],.85,.878,'column',40.),
  'orange':((.88,.15,.95),[0,1,0],.88,.864,'orange',40.),
  'rear':((-.55,.69,-.8),[0,1,0],1.,.86,'orange',40.),
  'unibody':((.83,-.25,.87),[0,1,0],.86,.87,'orange',40.),
  'bare':((.74,.24,.95),[0,1,0],1.58,.871,'bare',48.),
  'back':((-.28,.55,-1.),TILT,.96,.87,'back',40.),
  'lift':((.91,.02,.72),[0,1,0],.98,.85,'lift',40.),
  'print':((.68,.74,-.62),OPTIC,1.03,.87,'print',40.),
  'showcase':((.99,.15,.82),[0,1,0],1.60,.876,'built',55.),
  'diagram':((.11,-.62,.80),TILT,.665,.88,'column',40.)
 }
 if tag.startswith('guide_'):
  d,u,aspect,fill,mode,width=mapping[tag[6:]]
  return (d,u,86.85/65.5,.878,mode,width)
 return mapping[tag]
def show(tag,objs,mats):
 view,up,asp,fill,mode,gap=view_setup(tag)
 title=tag
 module=['camera','posts','tops','backs']
 keep=['carrier']+{'orange':[],'print':[],'column':['posts','backs'],'bare':['tool'],'standoffs':module,'built':module+['cable','tool'],'whole':module+['tool','wrist','cable'],
  'mount':module,'body':module+['tool','cable'],'wire':module+['cable','tool'],'back':module+['cable'],'access':module,'lift':module}[mode]
 L=[]
 for k,o in objs.items():
  v=meta['parts'][k];g=v['group'];mov=v['move']
  o.hide_render=g not in keep;o.matrix_world=Matrix.Identity(4)
  if o.hide_render:continue
  o.data.materials[0]=mats[v['mat']]
  if mov.startswith('jaw'):o.location.x=(gap-40)*(.5 if mov.endswith('R') else -.5)
  if mov=='pinion':o.rotation_euler.z=(gap-40.)*math.pi/(2.512*18)
  if mode=='standoffs':
   dx={'backs':-14.,'carrier':0.,'posts':16.,'camera':38.,'tops':56.}
   o.location=Vector(OPTIC*dx[g])
  if mode=='lift' and g in module:
   if g=='backs':o.location=Vector(-OPTIC*17.)
   else:o.location=Vector(OPTIC*3.5+TILT*37.)
  if mode in ['body','wire'] and g=='tool' and k not in ('F52','F6servo13','metal','screw','F6servo18','FM5H'):
   o.data.materials[0]=mats['grey']
  L.append(k)
 bpy.context.view_layer.update()
 v=unit(np.array(view,float));x=unit(np.cross(up,v));y=np.cross(v,x);axes=np.column_stack((x,y,v))
 clouds=[]
 for k in L:
  if mode in ['wire','body','seat'] and k not in ('F50I','F6servo13','F52','USB') and not k.startswith('B201_'):continue
  data=np.load(display/(k+'.npz'))['v'];M=np.array(objs[k].matrix_world)
  clouds.append((data@M[:3,:3].T+M[:3,3])@axes)
 pts=np.concatenate(clouds,axis=0);ext=pts.max(0)-pts.min(0)
 mid=(pts.max(0)+pts.min(0))/2@axes.T
 scale=max(ext[0]/min(1.,asp),ext[1]*max(1.,asp))/fill
 s.render.resolution_x=round(size*min(1.,asp));s.render.resolution_y=round(size*min(1.,1./asp))
 cam=bpy.data.cameras.new('Ortho');cam.type='ORTHO';cam.ortho_scale=scale;cam.clip_end=2000
 eye=bpy.data.objects.new('CAM',cam);s.collection.objects.link(eye);eye.location=mid+v*610.
 eye.rotation_euler=Matrix(axes).to_euler();s.camera=eye
 # Three broad soft boxes and a thin catchlight for lens glass.
 boxes=[light(mid-x*96+y*130+v*145,mid,570000.,125.,'fff2e1',155.),
        light(mid+x*146+y*37+v*48,mid,340000.,106.,'dceaff',175.),
        light(mid+x*18+y*170-v*111,mid,670000.,110.,'ffffff',155.),
        light(mid+x*30-y*112+v*97,mid,139000.,36.,'c5defc',128.)]
 # Soft ground only on the wrist unit and trial pieces
 ground=None
 if mode not in ('body','wire'):
  if mode in ('built','whole'):
   h=min(float(np.min(np.load(display/(k+'.npz'))['v'][:,1]))for k in L)-.04
   bpy.ops.mesh.primitive_plane_add(size=1800.,location=(0,h,0),rotation=(-math.pi/2,0.,0.))
  else:
   h=pts[:,2].min()-1.5
   bpy.ops.mesh.primitive_plane_add(size=1600.,location=v*h,rotation=Matrix(axes).to_euler())
  ground=bpy.context.object;ground.data.materials.append(mats['floor'])
 s.render.filepath=str(out/(title+('_'+str(size)) + '.png'))
 print('rendering',title,scale,flush=True)
 bpy.ops.render.render(write_still=True)
 for o in boxes+[eye]+([ground]if ground else []):bpy.data.objects.remove(o,do_unlink=True)
 print('DONE',title,flush=True)
if __name__=='__main__':
 args=sys.argv[1:]
 size=int(args.pop(0));init();mats=materials()
 objs={k:object3d(k,mats[v['mat']]) for k,v in meta['parts'].items()}
 for tag in args:show(tag,objs,mats)
