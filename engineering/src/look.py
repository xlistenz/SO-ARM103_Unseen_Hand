from pathlib import Path
import numpy as np, os, sys
import mitsuba as mi, drjit as dr
from PIL import Image
try:mi.set_variant(os.environ.get("BRANCH_BACKEND","cuda_ad_rgb"))
except Exception:mi.set_variant('scalar_rgb')
out=Path(os.environ['UH_TEMP'])
A=np.asarray
T=mi.ScalarTransform4f
def normalized(x):return x/np.linalg.norm(x)
def render(mesh,palette,eye,name,sz,samples):
 w,h=sz
 v,n,f=mesh
 ez=normalized(A(eye,dtype=float));ex=normalized(np.cross([0,1.,0],ez));ey=np.cross(ez,ex)
 R=np.stack((ex,ey,ez),axis=1)
 p=v@R; a=p.min(0);b=p.max(0);L=max(b[0]-a[0],(b[1]-a[1])*w/h)*1.09
 v=(v-((a+b)/2)@R.T)/L
 props=mi.Properties()
 val=A([int(palette[j:j+2],16)/255 for j in (0,2,4)])
 val=((val+.055)/1.055)**2.4
 props['bsdf']=mi.load_dict({'type':'principled','base_color':{'type':'rgb','value':val.tolist()},'roughness':.37,'specular':.34})
 raw=mi.Mesh('study',len(v),len(f),props,has_vertex_normals=True,has_vertex_texcoords=False)
 data=mi.traverse(raw)
 data['vertex_positions']=np.ascontiguousarray(v,dtype='f').ravel();data['vertex_normals']=np.ascontiguousarray(n,dtype='f').ravel();data['faces']=np.ascontiguousarray(f,dtype='uint32').ravel();data.update()
 o=[0.,0.,0.]
 sensor=dict(type='orthographic',to_world=T().look_at(origin=(2*ez).tolist(),target=o,up=ey.tolist())@T().scale([.5,.5,1.]),sampler={'type':'independent'},film={'type':'hdrfilm','width':w,'height':h,'pixel_format':'rgba','rfilter':{'type':'box'}},near_clip=.001,far_clip=8.)
 scene=dict(type='scene',sensor=sensor,integrator=dict(type='path',max_depth=5,rr_depth=4,hide_emitters=True),component=raw,
            env={'type':'constant','radiance':{'type':'rgb','value':[.41,.44,.54]}})
 for j,(q,span,tint) in enumerate([(-.8*ex+ey+.82*ez,(.74,.51),[3.16,3.04,2.96]),(.92*ex+.14*ey+.49*ez,(.44,.63),[.98,1.12,1.23]),(.1*ex+ey-.89*ez,(.74,.33),[2.8,3.0,3.5])]):
  scene['light'+str(j)]={'type':'rectangle','to_world':T().look_at(origin=q.tolist(),target=o,up=[.15,.23,1.])@T().scale([*span,1.]),'emitter':{'type':'area','radiance':{'type':'rgb','value':tint}}}
 model=mi.load_dict(scene)
 acc=0;remaining=samples
 while remaining>0:
  k=min(remaining,max(1,2200000//(w*h)));remaining-=k
  im=mi.render(model,spp=k,seed=70777+remaining*38)
  dr.eval(im)
  acc=acc+np.array(im)*k
 acc/=samples;alpha=acc[:,:,3:];rgb=np.ascontiguousarray(acc[:,:,:3])
 if mi.variant().startswith('cuda'):
  try:
   filter_=mi.OptixDenoiser([w,h]);smooth=np.array(filter_(mi.TensorXf(rgb)))
   rgb=np.where(alpha>.9999,smooth,rgb)
  except Exception as e: print('Optional Optix filter:',str(e)[:90])
 rgb=np.maximum(rgb,0)/np.maximum(alpha,.001)
 rgb=.83-np.expm1(-np.maximum(0.,rgb-.83)/.17)*.17+np.minimum(0.,rgb-.83)
 data=np.concatenate([np.where(rgb<.0031308,rgb*12.92,1.055*rgb**(1/2.4)-.055),alpha],axis=2)
 image=Image.fromarray(np.rint(np.clip(255*data,0,255)).astype(np.uint8))
 image.save(out/(name+'.png'))
 print(name,w,h,flush=True)
