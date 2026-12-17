"""U-shaped skin extensions. Compare support, first-layer contact and segmentation in Studio."""
from printaxis import *
from studio import *
from extrusion import audit
import islands,sys
ORDER=['03','42','43','04','22','23','32','33','05','13','24','25','34','35','41']
TILT={'03':0.,'42':-3.5,'F43':31.,'L43':-9.,'04':-4.5,'22':-1.,'23':-13.,'32':2.8537,'33':-7.1761,'05':-3.5,'13':-2.5,'24':4.,'25':-3.5,'34':10.5,'35':-3.2549,'41':2.5,'52':5.5}
def trial_key(k):return k if k[1:]=='43' else k[1:]
def choose(k):return ('-z',TILT[trial_key(k)])
def chosen(k,m):yield 'H',choose(k)
def xy(key):
 a=key[0];k=key[1:]
 if k=='52':return (197.,38.)
 if k=='34':return (55.,32.)
 i=ORDER.index(k)
 return [(44.,128.,212.)[i%3], (209.,155.,114.,73.,32.)[i//3]+(0 if a=='F' else -41.)]
def matrix(axis,tilt):return R('y',tilt)@DIRS[axis]
def settings(k,options):
 axis,tilt=options[:2]
 u=matrix(axis,tilt)
 args=dict(group='cover',support=True,brim=3.,support_threshold_angle=37,support_object_xy_distance=.38,
           support_on_build_plate_only=0,support_interface_top_layers=3,outer_wall_speed='29,29',inner_wall_speed='44,44')
 if len(options)>2:args.update(options[2])
 return u,args
def raw(k,sub='lace'):
 p=TMP/sub/k[0]/(k+'.npz') if sub else cachepath(k[0],'final')/(k+'.npz')
 with np.load(p) as t:return tm.Trimesh(t['V'],t['F'],process=False)
def estimate(m,u):
 v=np.asarray(m.vertices)@u[:3,:3].T
 h=v[:,2]-v[:,2].min()
 p=h[m.faces].mean(axis=1)
 z=m.face_normals@u[2,:3]
 b=(z<-.65)&(p<.19)
 n=m.area_faces*np.maximum(-z,0)
 bed=n[b].sum()
 contact=v[h<.21,:2]
 reach=np.linalg.norm(np.ptp(contact,axis=0))
 vol=(n*np.where((z<-.798)&(p>.28),p,0)).sum()
 over=np.sum(np.where((z<-.798)&(p>.28),n,0))
 return float(bed),float(reach),float(vol/1000),float(over),float(h.max())
def optimal(m,axis='-z'):
 choices=[]
 for pitch in np.arange(-31,31.01,.5):
  u=matrix(axis,pitch)
  b,p,v,s,h=estimate(m,u)
  score=v+s*.005+h*.07+240./(b+7.)+52./(p+3.)
  choices.append((score,float(pitch)))
 return axis,min(choices)[1]
def variants(k,m):
 yield 'A',('-z',0)
 a,ang=optimal(m,'-z')
 yield 'B',(a,ang if ang else (7.5 if k[1:] in ('22','32','24','34','52') else -7.5))
 custom={'03':'-y','42':'-x','43':'-x' if k[0]=='L' else '-y','04':'-x','22':'-y','32':'y','05':'-y','13':'x','34':'x','41':'x','52':'x'}
 yield 'C',(custom.get(k[1:],'z'),0)
def batch(folder,choose,keys,source='lace'):
 from build import plate_check
 folder.mkdir(exist_ok=True,parents=True)
 option={}
 plates=[]
 for key in keys:
  m=raw(key,source)
  for tag,pose in choose(key,m):
   u,args=settings(key,pose)
   name=tag+key+' - hood'
   placed=m.copy().apply_transform(u)
   pos=xy(key) if key not in ['L43','F52'] else (68.,124.) if key=='L43' else (176.,124.)
   stamp=tag+('2' if key in ['L43','F52'] else '1')
   if stamp not in [s for s,_ in plates]:plates.append((stamp,[]))
   plate=dict(plates)[stamp]
   plate.append(dict(name=name,mesh=placed,xy=pos,settings=profile(**args),source=u))
   option[tag+key]=dict(options=pose,estimate=estimate(m,u))
 plate_check(plates)
 save_json(folder/'option.json',option)
 coords=pack(folder/'input.3mf',plates)
 save_json(folder/'centers.json',coords)
 studio(folder,'input.3mf','sliced.3mf',0)
 audit(folder,'sliced.3mf',save_paths=True)
 islands.D5=folder;islands.review(folder)
def default():
 return ['F'+k for k in ORDER]+['F52','L43']
if __name__=='__main__':
 args=sys.argv[1:]
 if args and args[0]=='compare':batch(TMP/'cap_trials_AB',lambda k,m:list(variants(k,m))[:2],args[1:] or default())
 elif args and args[0]=='experimental':batch(TMP/'cap_trials',variants,args[1:] or default())
 else:batch(TMP/'cap_confirm',chosen,args or default())
