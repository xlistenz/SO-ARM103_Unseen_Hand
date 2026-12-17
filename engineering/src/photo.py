"""Ray-traced illustrations of the actual assembly, with normal discontinuities at creases.
Mitsuba 3; opt-in GPU acceleration. Sensor and geometry are in metres within Mitsuba.
Print colours are an assembly key only."""
from stages import *
import mitsuba as mi
import drjit as dr
from PIL import Image
import gc
PALETTE.update(M3='#4688AA',PA2='#CC632E',wire='#F37549',boxsample='#DD9947',frost='#DAE7E5',obstacle='#AEBDC5',highlight='#EE7354')
PALETTE.update(sample='#FFCF4A',rack='#96DFD6')
mi.set_variant(os.environ.get('UH_VARIANT','cuda_ad_rgb'))
Mt=mi.ScalarTransform4f
def color(x):
 c=rgb(x)
 return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def tri(name,v,n,f,c):
 spec=mi.Properties()
 base=color(c)
 metallic=c in ('metal','steel','power','screw','idler','cap','PA2','M3')
 plate=c in ('housing','dark','bus','guide','wire')
 b=dict(type='principled',base_color={'type':'rgb','value':base.tolist()},roughness=.28 if metallic else .47 if plate else .39,
        metallic=.78 if metallic else .0,specular=.58 if metallic else .31)
 if c in ('screw','idler'):b['roughness']=.34
 spec['bsdf']=mi.load_dict(b)
 raw=mi.Mesh(name,len(v),len(f),spec,has_vertex_normals=True,has_vertex_texcoords=False)
 p=mi.traverse(raw)
 p['vertex_positions']=np.ascontiguousarray(v*.001,dtype=np.float32).ravel()
 p['vertex_normals']=np.ascontiguousarray(n,dtype=np.float32).ravel()
 p['faces']=np.ascontiguousarray(f,dtype=np.uint32).ravel()
 p.update();return raw
def unit(q):return q/np.linalg.norm(q)
def view(parts,aspect,eye,up=(0,0,1),bleed=1.10,origin=None,span=None):
 z=unit(A(eye,dtype=np.float64));x=unit(np.cross(A(up),z));y=np.cross(z,x)
 rot=np.stack([x,y,z],axis=1)
 v=np.vstack([f.verts()@rot for f in parts.values()])
 a,b=v.min(0),v.max(0);center=((a+b)*.5)@rot.T if origin is None else A(origin)
 sx=max((b-a)[0],aspect*(b-a)[1])*bleed if span is None else span
 def uv(p):
  z=(A(p)-center)@rot
  return np.stack([.5+z[...,0]/sx,.5-z[...,1]*aspect/sx],axis=-1)
 info=dict(eye=z,up=y,mid=center,unit=sx,matrix=rot,box=[a,b])
 info['parts']={}
 for k,f in parts.items():
  p=uv(f.verts());info['parts'][k]=dict(a=p.min(0),b=p.max(0),pos=uv(pts(f.tr,f.mesh.centroid)))
 return info,uv
def ray(parts,path,eye=(.52,-1.,.45),up=(0.,0.,1.),size=(900,680),spp=12,bleed=1.12,origin=None,span=None,ground=False,
        denoise=True,alpha=None,energy=1.,satin=False,meta=None):
 if alpha is None:alpha=ground is False
 W,H=[int(i) for i in size]
 info,uv=view(parts,W/H,eye,up,bleed,origin,span);info['resolution']=[W,H]
 if meta:info['marks']={k:uv(v) for k,v in meta.items()}
 mid=info['mid']*.001
 ex,ey,ez=info['matrix'].T
 sx=info['unit']*.001;extent=info['box'][1][2]-info['box'][0][2]
 # camera handedness: Mitsuba's local X points left and +Y points up.
 pos=mid+ez*(sx*1.75+extent*.001+1.)
 tran=Mt().look_at(origin=pos.tolist(),target=mid.tolist(),up=ey.tolist())@Mt().scale([sx/2.,sx/2.,1.])
 filmdict=dict(type='hdrfilm',width=W,height=H,pixel_format='rgba' if alpha else 'rgb',rfilter={'type':'box'})
 sensor={'type':'orthographic','to_world':tran,'sampler':dict(type='independent'),'film':filmdict,'near_clip':.001,'far_clip':10.}
 scene=dict(type='scene',integrator=dict(type='path',max_depth=5,rr_depth=4,hide_emitters=bool(alpha)),sensor=sensor,
            env={'type':'constant','radiance':{'type':'rgb','value':np.array([.48,.51,.58])*energy}})
 if ground is not False:
  height=float(ground) if ground is not True else -.08
  floor={'type':'rectangle','to_world':Mt().translate([mid[0],mid[1],height*.001])@Mt().scale([5.,5.,1.]),
         'bsdf':{'type':'diffuse','reflectance':{'type':'rgb','value':[.71,.759,.78]}}}
  scene['floor']=floor
 center=mid
 # Softboxes are placed relative to the camera; for a nearly vertical view
 # add a small azimuth component to avoid an ill-defined vertical axis.
 for j,(v,s,c) in enumerate([(-.77*ex+.98*ey+.75*ez+np.array([0,0,.34]),(.80,.52),[3.3,3.16,2.92]),
             (.90*ex+.12*ey+.40*ez+np.array([0.,0.,.13]),(.38,.76),[1.1,1.28,1.43]),
             (.27*ex+1.*ey-.95*ez+np.array([0,0,.43]),(.76,.34),[2.45,2.55,2.82])]):
  p=center+v*max(.31,sx)
  t=Mt().look_at(origin=p.tolist(),target=center.tolist(),up=[.13,.17,1.])@Mt().scale([s[0]*max(.31,sx),s[1]*max(.31,sx),1.])
  scene['panel'+str(j)]={'type':'rectangle','to_world':t,'emitter':{'type':'area','radiance':{'type':'rgb','value':(np.array(c)*energy).tolist()}}}
 for i,(nm,v,n,f) in enumerate(shape_groups(parts)):
  scene['solid'+str(i)]=tri('m'+str(i),v,n,f,nm)
 tic=time.time();loaded=mi.load_dict(scene)
 acc=None;remaining=spp;calls=0
 limit=int(os.environ.get('UH_RAYS','1850000'))
 while remaining:
  k=min(remaining,max(1,limit//(W*H)));remaining-=k
  if calls==0:print(path.name,W,H,'spp',spp,'chunk',k,flush=True)
  im=mi.render(loaded,spp=k,seed=30313+calls*10393)
  dr.eval(im)
  im=np.array(im)
  if acc is None:acc=im*k
  else:acc+=im*k
  del im;calls+=1
 acc/=float(spp)
 a=acc[:,:,3:] if alpha else None
 q=np.ascontiguousarray(acc[:,:,:3])
 if denoise and mi.variant().startswith('cuda'):
  try:
   fn=mi.OptixDenoiser([W,H])
   v=fn(mi.TensorXf(q))
   dr.eval(v)
   den=np.array(v)
   q=np.where(a>.9999,den,q) if alpha else den
   del fn,v,den
  except Exception as e:
   print('Optix optional filter',str(e)[:230],flush=True)
 q=np.maximum(q,0.)
 if alpha:q/=np.maximum(a,.001)
 # Retain highlight falloff on polished steel and specular plastic.
 q=.82-np.expm1(-np.maximum(0.,q-.82)/.18)*.18+np.minimum(0.,q-.82)
 q=np.where(q<.0031308,q*12.92,1.055*q**(1./2.4)-.055)
 if alpha:q=np.concatenate((q,a),axis=2)
 out=Image.fromarray(np.rint(np.clip(q*255.,0.,255.)).astype(np.uint8))
 out.save(path)
 save_json(path.with_suffix('.json'),info)
 print('saved',path.name,'render',round(time.time()-tic,2),flush=True)
 del loaded,scene,filmdict
 gc.collect();dr.flush_malloc_cache()
 return path
def setup(name):
 if name in ['angle1','angle2','angle3','angle4']:
  index=int(name[-1])-1
  x,y,z,s=[(-.85,-1.,.44,56),(-1.09,-1.,.53,51),(-1.18,-1.,.57,68),(-.91,-1.,.38,44)][index]
  q=[s,-12.,12.,26.,2.789,41.475]
  parts={**arm('L',q,40.,base=T(0,250,0)),**arm('F',q,40.,base=T(0,-250,0))}
  return parts,dict(eye=(x,y,z),size=(1680,990),ground=True,bleed=1.18)
 if name in ('hero','hero2','hero3','align','spread'):
  eye={'hero':(.87,1.,.42),'hero2':(1.1,1.,.57),'hero3':(-1.10,-1.,.49),'align':(1.,-.35,.23),'spread':(.87,1.,.42)}[name]
  return pair(0,name=='hero3'),dict(eye=eye,size=(1680,989),ground=name!='spread',bleed=1.18)
 if name in STEP_ORDER:
  t,eye,up={
   'seat':(.10,(.98,-.64,.52),(0,0,1)),
   'rods':(.7,(.46,-1.25,.84),(0,0,1)),
   'comb':(.55,(.28,-1.,.42),(0,0,1)),
   'loose':(.05,(.26,-.49,-1.15),(0,1,0)),
   'drop':(.04,(.30,-1.,.54),(0,0,1)),
   'release':(.61,(.32,-1.,.40),(0,0,1)),
   'seatkey':(.9,(0,0,-1.),(0,1,0)),
   'nails':(.37,(-.32,-.50,-1.04),(0,1,0)),
   'drive':(.1,(.92,-.53,.67),(0,0,1)),
   'gauge':(.42,(-.44,-1.,.69),(0,0,1)),
   'tight':(1.,(0,0,1.),(0,1,0)),
   }[name]
  return instr(name,t),dict(eye=eye,up=up,size=(1250,880),bleed=1.12)
 if name=='pin':
  p=instr('nails',.58)
  return p,dict(eye=(-.34,-.41,-1.30),up=(0.,1.,0.),origin=[46.5,-8.5,-2.],span=38.,size=(1040,790))
 if name=='engage':
  return instr('tight',.04),dict(eye=(.37,-1.,.36),size=(1150,1080))
 if name in ['pair1','pair2','pair3']:
  eye={'pair1':(-.755,-1.,.405),'pair2':(-1.3,-1.,.41),'pair3':(-.94,-1.,.315)}[name]
  return pair(0,name!='pair1'),dict(eye=eye,size=(1640,890),ground=True,bleed=1.19)
 if name in ['exF','exL']:
  return exploded(name[-1]),dict(eye=(.31,-1.,.34),size=(1680,1080),bleed=1.11)
 if name in ['exG','exG2']:
  return extool(w=50.),dict(eye=(.45,-1.28,.78) if name=='exG' else (-.59,-1.,.52),size=(1150,1440),bleed=1.08)
 if name in ['handle','root','wrist']:
  return joint('L' if name=='handle' else 'F',{'handle':'handle','root':'base','wrist':'wrist'}[name]),dict(eye={'handle':(.72,1.,.26),'root':(-.9,.87,.49),'wrist':(.9,-.86,.61)}[name],size=(1080,820))
 if name in ['port46','port47']:
  return install_driver(name[-2:]),dict(eye=(.28,.69,-1.30),up=(1.,0.,0.),size=(1110,840))
 if name in ['bus','cam','wireL']:
  return arm('L' if name=='wireL' else 'F',showcap=False,accent=True),dict(eye=(.07,-1. if name=='cam' else 1.,.17),size=(1400,860),bleed=1.08)
 if name=='block':
  return tool(w=78.),dict(eye=(.23,-.3,1.8),up=(0.,1.,0.),size=(1320,820))
 if name=='gears':
  return {k:v for k,v in tool(w=64.).items() if k.startswith(('F60','F61','F63','F64','F65','bearing','F6horn','F6screw'))},dict(eye=(0,0,1.),up=(0.,1.,0.),size=(1410,746))
 if name=='uncap':
  d=registry('F')
  return {k:v.move((v.tr[:3,2]*20. if k in d and d[k]['label'] in CAPS else np.zeros(3))) for k,v in arm('F',accent=True).items()},dict(eye=(.51,-1.,.47),size=(1440,990))
 if name in ('studio','f','l','reverse'):
  if name=='studio':
   p=arm('F',[0,-17,18,30,2.789,41.475],40.,base=T(0,265,0))
   p.update(arm('L',[0,-17,18,30,2.789,41.475],40.,base=T(0,-265,0)))
   return p,dict(eye=(.72,-1.,.49),size=(1520,920),ground=True,bleed=1.24)
  return arm('F' if name!='l' else 'L'),dict(eye=(.55,-1.,.36) if name!='reverse' else (.55,1.,.37),size=(1200,950))
 if name=='tip':
  return tool(w=44),dict(eye=(.65,.76,1.45),up=(0.,1.,0.),size=(1280,1000))
 if name=='motion':
  return {k:v for k,v in tool(w=66.).items() if k.startswith(('F61','F63','F64','F65','bearing','F6horn','F6screw'))},dict(eye=(0,0,1.),up=(0.,1.,0.),size=(1530,650))
 from stage_art import art
 return art(name)
def make(name,scale,spp,place=SCR):
 parts,arg=setup(name)
 arg['size']=[round(p*scale) for p in arg['size']]
 out=place/(name+'.png')
 return ray(parts,out,**arg,spp=spp)
if __name__=='__main__':
 for k in sys.argv[3:]:make(k,float(sys.argv[1]),int(sys.argv[2]),OUT if float(sys.argv[1])>=1. else SCR)
