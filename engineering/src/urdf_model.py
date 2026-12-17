"""Two kinematic-only URDF models of the shipped assemblies. Relative OBJ geometry in metres.
All transforms originate in physical node coordinates. No collision proxies, dynamics or controllers.
"""
from frames import *
from packet import installed,GR0,PITCH,TMP
from tones import paint_id,tag,PALETTE,rgb
from studio import save_json,text_json,digest
from pathlib import Path
import numpy as np
import trimesh as tm
import sys,warnings
out=Path('04_cad/kinematics')
HALF=18.*PITCH/(2.*np.pi)
BOUNDS=[(-70.,70.),(-82.,78.),(-77.,80.),(-83.,84.),(-80.,85.),(3.,84.)]
def asnum(data):return ' '.join('%.14g'%f if abs(f)>1.e-14 else '0' for f in np.ravel(data))
def to_SI(f):
 a=f.copy();a[:3,3]*=.001;return a
def origin(obj,tr):
 with warnings.catch_warnings():
  warnings.simplefilter('ignore',UserWarning)
  angles=Rot.from_matrix(tr[:3,:3]).as_euler('xyz')
 assert np.allclose(Rot.from_euler('xyz',angles).as_matrix(),tr[:3,:3],atol=1e-11)
 ET.SubElement(obj,'origin',xyz=asnum(tr[:3,3]*.001),rpy=asnum(angles))
def classify(a,k,v):
 if a=='F':
  if k in ['F61','F6horn','F6screw']:return 'pinion_link',GR0
  if k[:3] in ('F62','F63','F64'):
   side=k[-1];sign=1 if side=='R' else -1
   return 'finger_'+side.lower(),GR0@T(sign*20.,0.,FRAME_TIP)
 if a=='L' and v['node']==6:return 'trigger_link',np.eye(4)
 return LN[v['node']],np.eye(4)
def create(arm):
 d=installed(arm);name='UH02_'+tag(arm)
 (out/'meshes').mkdir(parents=True,exist_ok=True)
 f=out/(name+'.urdf');robot=ET.Element('robot',name=name)
 robot.append(ET.Comment(' Kinematics and visual verification only. Zero effort and velocity are placeholders: never send this model to hardware. See README.md and NOTICE.md. '))
 registry={};used={};groups={};nodes={};colors=sorted(set(paint_id(k,v) for k,v in d.items()))
 for k in colors:
  m=ET.SubElement(robot,'material',name=k);ET.SubElement(m,'color',rgba=asnum(np.r_[rgb(k),1.]))
 for k,v in d.items():
  key,base=classify(arm,k,v)
  q=inv(base)@v['tr'];color=paint_id(k,v)
  items=groups.setdefault((key,color),[]);items.append((k,v['mesh'].copy().apply_transform(q)))
  registry[k]=dict(link=key,color=color,part_to_link_mm=q)
 def link(key):
  assert key not in nodes
  element=ET.SubElement(robot,'link',name=key);nodes[key]=element
  for (ln,color),parts in groups.items():
   if ln!=key:continue
   ident=arm+'_'+ln+'_'+color;mf=Path('meshes')/(ident+'.obj');ob=ET.SubElement(element,'visual',name=ident)
   ET.SubElement(ET.SubElement(ob,'geometry'),'mesh',filename=mf.as_posix(),scale='1 1 1')
   ET.SubElement(ob,'material',name=color)
   bodies=tm.util.concatenate([v for k,v in parts])
   bodies.apply_scale(.001)
   assert np.isfinite(bodies.vertices).all() and bodies.is_volume
   text=tm.exchange.obj.export_obj(bodies,include_normals=False,include_texture=False,include_color=False,digits=10,header='UH02H scene geometry in metres. For visualization only.')
   (out/mf).write_text(text,encoding='ascii',newline='\n')
   used[ident]=dict(link=ln,file=mf.as_posix(),sha256=digest(out/mf),members=[k for k,v in parts],faces=len(bodies.faces),bounds_m=bodies.bounds)
 def joint(key,parent,child,location,axis=None,lim=None,follow=None):
  link(child)
  elem=ET.SubElement(robot,'joint',name=key,type=('fixed' if axis is None else 'prismatic' if follow else 'revolute'))
  ET.SubElement(elem,'parent',link=parent);ET.SubElement(elem,'child',link=child)
  origin(elem,location)
  if axis is not None:
   ET.SubElement(elem,'axis',xyz=asnum(axis))
   ET.SubElement(elem,'limit',lower=asnum(lim[0]),upper=asnum(lim[1]),effort='0',velocity='0')
   if follow:ET.SubElement(elem,'mimic',joint='gripper',multiplier=asnum(follow),offset='0')
 link('table_origin')
 joint('mount','table_origin',LN[0],J[0])
 for i in range(5):joint(JN[i],LN[i],LN[i+1],J[i+1],[0,0,1],np.deg2rad(BOUNDS[i]))
 if arm=='L':
  joint('gripper',LN[5],'trigger_link',J[6],[0,0,1],np.deg2rad(BOUNDS[5]))
 else:
  joint('tool_fixed',LN[5],'tool_frame',GR0)
  joint('gripper','tool_frame','pinion_link',np.eye(4),[0,0,1],(A([2.,82.])-40.)/(2*HALF))
  joint('tip_center','tool_frame','tcp',T(0.,0.,FRAME_TIP))
  for side,sign in [('r',1.),('l',-1.)]:
   joint('slide_'+side,'tool_frame','finger_'+side,T(sign*20.,0.,FRAME_TIP),[sign,0,0],[-.019,.021],HALF*.001)
  camera=text_json(Path('02_mechanism/camera_space.json'))
  z=A(camera['aim']);x=np.r_[1.,0.,0.];y=np.cross(z,x)
  joint('hypothetical_optical','tool_frame','camera_optical_reference',rr(x,y,z,camera['lens']))
  joint('outlet_reference','tool_frame','camera_cable_exit',T(*camera['outlet']))
 ET.indent(robot,space='  ');ET.ElementTree(robot).write(f,encoding='utf-8',xml_declaration=True)
 assert sorted(k for mesh in used.values() for k in mesh['members'])==sorted(d)
 save_json(out/(arm+'_map.json'),dict(urdf=f.name,sha256=digest(f),parts=registry,meshes=used,scale='metres for OBJ and URDF; part_to_link_mm translation in mm',root='table_origin'))
 print(name,len(d),'parts',len(used),'visuals',len(nodes),'links',flush=True)
if __name__=='__main__':
 for key in 'LF':create(key)
