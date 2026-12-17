"""Independent installation checks using installed meshes in common link frames.
Classify thread contact separately. The broad phase uses boxes plus FCL triangle
contacts. The amount of overlap is the volume from a second manifold boolean.
"""
from rangecheck import *
from fixings import bolts
from fit import polyfit,mf,transform
from studio import save_json
Q0=np.r_[0.,0.,0.,0.,2.789,38.]
D2=Path('02_mechanism')
def overlaps(a,Q=Q0,wd=40.):
 d=installed(a)
 n=topose(d,Q,wd)
 mm={k:v['mesh'].copy().apply_transform(n[k]) for k,v in d.items()}
 # use the actual mesh box in the common frame
 bb={k:v.bounds for k,v in mm.items()}
 tree={k:Item(v) for k,v in mm.items()}
 screws={t.id:t for t in bolts(a,d)}
 def tag(k,l):
  for x,y in ((k,l),(l,k)):
   if x in screws:
    s=screws[x]
    motor=d[y]['group']=='motor' or y=='F6servo13'
    disk=d[y]['group'] in ('drive','idler')
    if motor and s.group in ('case','pinion','centre'):return 'threadM'
    if disk and s.group in ('drive','idler'):return 'threadH'
    if s.group=='bearing' and y=='F60':return 'pilot'
    if s.group=='pcb' and y==a+'02':return 'pilot'
    if s.group=='joint' and y in [a+'00','L50']:return 'pilot'
  return 'inspect'
 cache={}
 def mfpart(k):
  if k not in cache:cache[k]=mf(mm[k])
  return cache[k]
 out=[]
 for k,l in itertools.combinations(d,2):
  near=np.minimum(bb[k][1],bb[l][1])-np.maximum(bb[k][0],bb[l][0])
  if min(near)<2.e-4:continue
  if not tree[k].contact(tree[l]):continue
  v,xx=polyfit(mfpart(k),mfpart(l))
  assert np.isfinite(v),[k,l,v]
  typ=tag(k,l)
  if v>.0003:
   out.append([k,l,typ,v,*A(xx).ravel()])
   if typ=='inspect' and v>.005:print(k,l,'mm3',round(v,4),xx.round(2).tolist(),flush=True)
 with open(D2/('contacts_'+a+'.csv'),'w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(['part1','part2','class','contact_mm3','xmin','ymin','zmin','xmax','ymax','zmax']);w.writerows(out)
 return out
def approach(a):
 # Access before installing wires. Check all plastic around a single drive
 # and the other side of its yoke. A beam starting at the head underside
 # represents shank access and screw head travel. No handle envelope assumed.
 d=installed(a);m=linkmeshes(d)
 bts=bolts(a,d)
 parts={k:Item(v) for k,v in m.items() if d[k]['group']=='PETG' and d[k]['label'] not in ('CAM','BUS','CAM_S','BUS_S')}
 out=[]
 for b in bts:
  if b.existing:continue
  if b.group=='centre':continue # drive-plate screw is installed before the arm link.
  if b.group=='pcb':continue
  i=b.node
  for dia,L,kind in [(b.head+.10,10.,'head'),(3.4,68.,'driver')]:
   h=fcl.Cylinder(dia/2.,L-.025)
   shaft=fcl.CollisionObject(h,ft(b.mat@T(0,0,(L+.025)/2)))
   for k,p in parts.items():
    if d[k]['node']!=i:continue
    dist=gap(shaft,p.o)
    out.append([b.id,b.target,b.group,kind,dia,L,k,dist])
    if dist<.005:print('tool',a,b.id,b.target,kind,'vs',k,round(dist,3),flush=True)
 with open(D2/('access_'+a+'.csv'),'w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(['screw','carrier','group','test','dia_mm','length_mm','part','radial_or_end_gap_mm']);w.writerows(out)
 return out
if __name__=='__main__':
 for a in sys.argv[1:] or ('L','F'):
  print(a,flush=True)
  approach(a)
  overlaps(a)
