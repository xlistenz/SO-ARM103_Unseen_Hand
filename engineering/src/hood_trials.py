"""Independent orientation study of the thin wrist guard. Master is not touched."""
from cowlprint import *
from build import plate_check
def review(folder):
 data=text_json(folder/'weights.json')['parts'];rows={}
 for k,s in data.items():
  x=np.load(folder/'paths'/(k+'.npy')).astype(float)
  z,n=np.unique((x[:,2]+.5*x[:,6]).round(4),return_counts=True)
  holes=np.where(np.diff(z)>.1602)[0];labs=k.split()[0]
  info=text_json(folder/'islands'/(labs+'.json'))
  row=dict(tilt=float(k.split()[-1]),misses=[float(z[i]) for i in holes],floating=info['floating'],weak=len(info['weak']),
   n=len(z),area=info['first_union_area_mm2'],mass=s['g'],last_layer_mm=z[-1],lines_last=n[-1],extra=s['extra_g'])
  print(labs,row,flush=True);rows[labs]=row
 save_json(folder/'angles.json',rows)
def run(folder):
 folder.mkdir(exist_ok=True)
 m=raw('F41');p=[]
 for i,h in enumerate([0.,1.25,1.75,2.,2.25,2.5,2.75,3.00,3.12,3.25,3.5,3.75,4.,4.25,4.5,5.,5.5,6.,6.5,7.]):
  u,args=settings('F41',('-z',h))
  name='H%02d - F41 %.3f'%(i,h)
  p.append(dict(name=name,mesh=m.copy().apply_transform(u),xy=(39.+58.*(i%4),218.-43.*(i//4)),settings=profile(**args),source=u))
 plates=[('H41 angular calibration',p)];plate_check(plates)
 coords=pack(folder/'input.3mf',plates)
 save_json(folder/'centers.json',coords)
 studio(folder,'input.3mf','sliced.3mf',0)
 audit(folder,'sliced.3mf',save_paths=True)
 islands.D5=folder;islands.review(folder);review(folder)
if __name__=='__main__':run(TMP/'hood_angle')
