"""Author, reopen, slice, then inspect deposited material using the installed Bambu Studio CLI."""
from design import *
import zipfile,shutil
os.environ['UH_TEMP']=str(TMP)
os.environ.setdefault('NUMBA_CACHE_DIR',str(TMP/'numba'))
load_fk()
import studio
studio.SOURCE=P/'01_inputs/X1C_PETG.json'
NAMES=['F50I_Orange_B201_M2p5']
COLOURS=['#FC913A']
def laydown():
 return R('z',float(os.getenv('AZIMUTH',0.)))@R('y',float(os.getenv('TILT_Y',0.)))@R('x',float(os.getenv('TILT_X',-ANGLE)))
def profile(idx,h,supp=False):
 c=studio.default_settings()
 studio.update(c,filament_colour=COLOURS[idx],layer_height=h,
      outer_wall_speed=34,inner_wall_speed=55,bridge_speed=17,filament_bridge_speed=17,
      enable_overhang_speed=1,overhang_1_4_speed=27,overhang_2_4_speed=20,overhang_3_4_speed=15,overhang_4_4_speed=12,
      initial_layer_speed=21,initial_layer_infill_speed=30,
      top_shell_layers=7,bottom_shell_layers=7,wall_loops=5,
      top_shell_thickness=1.12,bottom_shell_thickness=1.12,
      enable_support=int(supp),support_threshold_angle=int(os.environ.get('OVERHANG','38')),
      support_type=os.environ.get('SUPP_TYPE','normal(auto)'),support_style=os.environ.get('SUPP_STYLE','snug'),
      support_on_build_plate_only=int(os.environ.get('BED_ONLY','0')),
      support_remove_small_overhang=0,support_interface_top_layers=3,support_interface_bottom_layers=2,support_interface_spacing=.40,
      brim_type=os.environ.get('BRIM','outer_only'),brim_width=4.,brim_object_gap=.18,
      support_top_z_distance=.24,support_bottom_z_distance=.24,support_object_xy_distance=.40)
 return c
def item(n,m,rot=np.eye(4),xy=(128,128),pose=np.eye(4)):
 p=tri(TMP/(m+'.stl')).apply_transform(rot)
 return dict(name=n,mesh=p,xy=xy,source=rot,pose=pose@inv(rot),settings={})
def setup(idx,model):
 return [item(NAMES[idx],model,laydown())]
def stamp(src,dst,title):
 import xml.etree.ElementTree as ET
 with zipfile.ZipFile(src)as z,zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED,compresslevel=4)as w:
  for name in z.namelist():
   buf=z.read(name)
   if name=='3D/3dmodel.model':
    import re
    desc='B201 38 x 38 x 1.5 mm / SO-ARM103 follower / Generic PETG on X1C 0.4 textured PEI / F50I, monolithic replacement / M2.5 x 9 standoffs'
    for k,v in [('CreationDate','2026-12-23'),('Description',desc),('Title',title)]:
     buf=re.sub(r'(<metadata name="'+k+r'">).*?(</metadata>)',lambda x:x.group(1)+v+x.group(2),buf.decode(),flags=re.S).encode()
   w.writestr(name,buf)
def build(idx,model,folder,h=.16,supp=False):
 p=TMP/folder;p.mkdir(parents=True,exist_ok=True)
 c=profile(idx,h,supp);title='UNSEEN HAND | F50 Integrated | '+NAMES[idx]+' | PETG'
 poses=studio.pack(p/'packed.3mf',[(NAMES[idx].replace('_',' '),setup(idx,model))],c,title=title)
 studio.save_json(p/'centers.json',poses)
 stamp(p/'packed.3mf',p/'input.3mf',title)
 studio.studio(p,'input.3mf','saved.3mf',prefix='save',timeout=390)
 stamp(p/'saved.3mf',p/'project.3mf',title)
 studio.studio(p,'project.3mf','sliced.3mf',0,prefix='check',timeout=500)
 verify(p,h)
def verify(p,h):
 import extrusion
 data=extrusion.audit(p,archive='sliced.3mf',save_paths=True)
 from islands import getpaths,continuity,score,label_cache
 label_cache(p)
 audit={}
 for n,weight in data['parts'].items():
  a,e=getpaths(p,n,weight)
  v=continuity(a,e,h)
  labels=np.load(p/'features'/(n+'.npz'))
  ls=labels['features'];ix=labels['i']
  trace=score(a,e,h);feats={}
  assert len(trace)==len(ix)
  for i,l in enumerate(ls):
   ind=np.flatnonzero(ix==i);m=ind[np.argmax(trace[ind,6])]
   feats[str(l)]=np.r_[trace[m,6],a[m,:2],trace[m,0]].round(3)
  v.update(max_open_segment_by_feature=feats)
  k=np.argsort(trace[:,6])[::-1][:20]
  v.update(open_top20_xyz_dxy_width=np.column_stack((trace[k,6],a[k,:5],a[k,7])).round(4))
  print(n,weight['layers'],'layers',round(weight['g'],2),'g',v['components'],'islands','bad',len(v['floating']),v['floating'][:3],'weak',len(v['weak']),'first',v['first_union_area_mm2'],flush=True)
  print('open segments',{n:g.tolist()for n,g in feats.items() if g[0]>1.0},flush=True)
  audit[n]=v
 studio.save_json(p/'paths_check.json',audit)
if __name__=='__main__':
 for u in sys.argv[1:]:
  idx,model,folder,h,sp=u.split(':')
  if idx=='v':verify(TMP/folder,float(h))
  else:build(int(idx),model,folder,float(h),bool(int(sp)))
