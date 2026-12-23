"""Reconstruct printable interstices directly from the SIMP density samples."""
from design import *
from scipy.ndimage import gaussian_filter as gf
from skimage.measure import find_contours
from shapely.geometry import Polygon, Point
from shapely import make_valid
from scipy.interpolate import splprep,splev
def data(key):
 source=TMP/'simp'/key/'field.npz'
 if not source.exists():source=D/'fields'/key/'field.npz'
 f=np.load(source)
 mm=f['mask'];rho=f['density'];protect=np.zeros_like(mm);protect[mm]=f['keep']
 return f,mm,rho,protect
def pocket(key,iso=.5,blur=.52,rounding=.76,min_area=5.,tol=.09):
 f,mm,rho,protect=data(key)
 y,z=f['yy'],f['zz']
 field=rho.copy()
 field[~mm]=1.
 field[protect]=1.
 base=np.r_[y[0],z[0]]
 spacing=A([np.diff(y)[0],np.diff(z)[0]])
 field=gf(np.pad(field,6,constant_values=1.),blur/spacing)
 out=[]
 for pts in find_contours(field,iso):
  p=(pts-5.5)*spacing+base
  poly=Polygon(p)
  if len(p)<6 or poly.area<min_area:continue
  p1=poly.buffer(-rounding,quad_segs=12).buffer(rounding,quad_segs=12)
  if p1.is_empty:continue
  for u in ([p1] if p1.geom_type=='Polygon' else p1.geoms):
   if u.geom_type!='Polygon' or u.area<min_area:continue
   tt=np.linspace(0,u.length,max(17,int(u.length/.4)))
   pts=A([u.exterior.interpolate(q).coords[0]for q in tt])
   tck,_=splprep(pts.T,k=3,per=True,s=len(tt)*tol**2)
   co=A(splev(np.arange(max(16,round(u.length/.98)))/max(16,round(u.length/.98)),tck)).T
   assert Polygon(co).is_valid
   out.append(co)
 return sorted(out,key=lambda p:-Polygon(p).area)
def report(keys):
 for k in keys:
  f,mm,r,pr=data(k)
  p=pocket(k)
  print(k,'void pockets',[(round(Polygon(u).area,2),A(Polygon(u).bounds).round(1).tolist())for u in p])
if __name__=='__main__':report(sys.argv[1:])
