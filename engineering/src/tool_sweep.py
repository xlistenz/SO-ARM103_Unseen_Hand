"""Full-assembly narrow phase with both travelling jaws, guide rails, bearings and fasteners.
Dimensions in mm. F6 central button screw and drive disk rotate with the pinion.
"""
from rangecheck import *
OUT=Path('02_mechanism')
def actuator(k):
 if k.startswith(('F62','F63','F64')):return k[-1]
 if k in ('F61','F6horn','F6screw'):return 'P'
 return 'S'
def matrix(group,width):
 if group=='P':return R('z',(width-40.)*10./PITCH)
 if group=='R':return T(.5*(width-40.),0,0)
 if group=='L':return T(-.5*(width-40.),0,0)
 return np.eye(4)
def stroke(step=.10,write=True):
 data={k:p for k,p in installed('F').items() if p['node']==5}
 objects={k:Item(p['mesh'].copy().apply_transform(inv(GR0)@p['tr'])) for k,p in data.items()}
 checks=[]
 for i,j in itertools.combinations(objects,2):
  if actuator(i)==actuator(j):continue
  if {i,j} in [{'F6servo13','F6horn'},{'F6servo13','F6screw'}]:continue
  # broad phase with the swept X of the jaw, and a loose pinion cylinder
  def span(k):
   u=objects[k];g=actuator(k)
   if g=='P':return A([-10.,-10.,u.b0[2]]),A([10.,10.,u.b1[2]])
   dx=[0.,0.,0.] if g=='S' else [22.,0.,0.]
   return u.b0-dx,u.b1+dx
  a,b=span(i);c,d=span(j)
  if max(np.max(c-b),np.max(a-d))<1.25:checks.append((i,j))
 rows=[];tic=time.time()
 n=int(round(84/step))+1
 for h,w in enumerate(np.linspace(0,84,n)):
  val={g:matrix(g,w) for g in 'PLR'}
  for k,v in objects.items():
   if actuator(k)!='S':v.update(val[actuator(k)])
  row=[w]
  for i,j in checks:
   a,b=objects[i],objects[j]
   if a.lower(b)>1.25:dist=1.25
   else:
    dist=min(1.25,a.distance(b))
    if dist<0 or a.contact(b):dist=0.
   row.append(dist)
  rows.append(row)
  if h%100==0:print(h,n,round(time.time()-tic,1),flush=True)
 rows=A(rows);res={}
 for ix,(i,j) in enumerate(checks):
  g=rows[:,ix+1]
  k=int(g.argmin())
  if g[k]<1.25:
   name=i+' vs '+j
   res[name]=dict(at=rows[k,0],gap=g[k],contact_count=np.sum(g<1.e-6),contact_openings=rows[g<1.e-6,0])
   print(name,round(g[k],4),rows[k,0],np.sum(g<1.e-6),flush=True)
 if write:
  with (OUT/'tool_sweep.csv').open('w',encoding='utf-8-sig',newline='') as f:
   writer=csv.writer(f);writer.writerow(['width_mm']+[i+' vs '+j for i,j in checks])
   writer.writerows(rows.round(6))
  save_json(OUT/'tool_sweep.json',dict(N=n,step=step,distance_cap=1.25,total_dynamic_pairs=len(checks),minima=res))
 return res
if __name__=='__main__':stroke(float(sys.argv[1]) if len(sys.argv)>1 else .1,len(sys.argv)<3)
