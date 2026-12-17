"""Installed mass & inertia ledger. Inputs are Studio's net E lengths, split motor models
and screw coordinates, with calibrated values replaceable in one place. Units g, mm.
"""
from packet import *
from loftwire import read_bank,cables,uniform_sample,ZERO,vec
from dyn import *
import csv
D3=Path('03_analysis')
STEEL=.00785
LEAD=5.
PCB=15.
def record(k,n,g,x,I,source,kind):
 return dict(id=k,node=n,g=g,com=x,inertia=I,source=source,kind=kind)
def box_inertia(g,s):
 z=A(s)**2
 return np.diag((z.sum()-z)*g/12.)
def local_shape(k,di,tr,source,kind,g=None):
 m=di['mesh']
 if g is None:g=m.volume*STEEL
 r=tr[:3,:3]
 return record(k,di['node'],g,pts(tr,m.center_mass),r@m.moment_inertia@r.T*(g/m.volume),source,kind)
def field_inertia(m,pts):
 c=np.mean(pts,axis=0)
 d=pts-c
 u=m* (d.T@d)/len(d)
 return c,np.trace(u)*np.eye(3)-u
def records(arm,folder,wire='wirefinal',width=40.,camg=0.,camcable=0.,lead=LEAD):
 pathdata=text_json(folder/'weights.json')['parts']
 pd={k.split(' - ')[0]:v for k,v in pathdata.items()}
 data=installed(arm)
 out=[]
 def motor(ident,i,tr):
  g=55.
  v=box_inertia(g,[45.23,24.73,36.5])
  r=tr[:3,:3]
  out.append(record(ident,i,g,tr[:3,3],r@v@r.T,'55 g nominal assembly incl. operating disks, case-centred approximation','motor'))
 for k,di in data.items():
  z=di['group'];i=di['node']
  t=change_width(k,width)@di['tr']
  if z=='PETG':
   assert k in pd,k
   info=pd[k];r=t[:3,:3]
   out.append(record(k,i,info['g'],pts(t,info['com']),r@A(info['inertia'])@r.T,'Studio extrusion midpoint quadrature, excluding supports and brim','PETG'))
  elif z=='motor':motor(k,i,t)
  elif z in ('drive','idler','PCB') or k=='F6horn' or k.startswith('F6servo'):continue
  elif k.startswith('rail'):out.append(local_shape(k,di,t,'solid rod, steel at 7.85 g/cm3','shaft'))
  elif k in ('bearing1','bearing2'):out.append(local_shape(k,di,t,'envelope treated as steel, 7.85 g/cm3, upper estimate','bearing'))
  elif z in ('steel','screw') or k.startswith('bearing_bolt'):
   out.append(local_shape(k,di,t,'fastener envelope at 7.85 g/cm3','screw'))
  else:raise ValueError([k,z])
 if arm=='F':
  # from servo.G2M; avoid loading the geometry kernel for a numerical study
  motor('FM6',5,GR0@inv(rr((0,1,0),(-1,0,0),p=(12.5,0.,22.9))))
 # A rigid PCB and its connector envelope. No camera by default.
 bp=data[arm+'02']['tr']
 out.append(record(arm+'PCB',0,PCB,pts(bp,[4.,0.,-7.2]),bp[:3,:3]@box_inertia(PCB,[42.,25.,10.])@bp[:3,:3].T,
                   'XIAO board estimate, fasteners separate','PCB'))
 if camg and arm=='F':
  out.append(record('CAM',5,camg,pts(GR0,[0,54.,-24.]),box_inertia(camg,[30.,32.,25.]),'optional load scenario only','option'))
 # Lump a fixed tail against each of the adjacent links. The moving lead is not
 # claimed to behave as rigid matter; an extra drag budget is imposed in the sweep.
 curves=cables(arm,ZERO,read_bank(arm,wire))
 ns=fk(ZERO)
 for span,pl in curves.items():
  if span=='CAM' and not camcable:continue
  if span=='CAM':
   # cumulative lengths of the slots that divide this reserved path among the links
   pos=uniform_sample(pl,720)
   x=np.array([pts(ns[data['F'+k]['node']]@data['F'+k]['tr'],[0,0,3.315]) for k in ['05','13','25','35','41','52']])
   ind=np.argmin(np.sum((pos[:,None]-x[None,:])**2,axis=-1),axis=1)
   g=camcable;kind='option'
  else:
   j=int(span[0]);k=int(span[1])
   pos=uniform_sample(pl,300)
   if j==0:ind=np.zeros(len(pos),dtype=int)
   else:
    cut=[0,.52,.26,.22,.52,.38][j]
    ind=np.where(np.arange(len(pos))<len(pos)*cut,j-1,j)
   g=lead;kind='wire'
  for j in np.unique(ind):
   piece=pts(inv(ns[j]),pos[ind==j])
   m=g*len(piece)/len(pos)
   centre,I=field_inertia(m,piece)
   out.append(record(arm+'wire'+span+'_'+str(j),int(j),m,centre,I,
                 'static lumped equivalent of flexible lead at reference posture',kind))
 assert len(set(a['id'] for a in out))==len(out)
 assert len([a for a in out if a['kind']=='screw'])==75
 assert len([a for a in out if a['kind']=='motor'])==6
 return out
def components(rows):
 return {kind:sum(p['g'] for p in rows if p['kind']==kind) for kind in sorted(set(p['kind'] for p in rows))}
def tabulate(folder,wire,commit=True):
 rows=[]
 for arm in 'FL':
  r=records(arm,folder,wire)
  print(arm,{k:round(v,2) for k,v in components(r).items()},round(sum(i["g"] for i in r),2))
  if commit:
   save_json(D3/('anchor_'+arm+'.json'),r)
   st=[]
   for width in ([0.,82.] if arm=='F' else []):
    sub=records(arm,folder,wire,width)
    save_json(D3/('mass_F_%02d.json'%width),sub)
   if arm=='F':
    opt=records(arm,folder,wire,camg=30.,camcable=15.)
    save_json(D3/'optional_camera_F.json',opt)
  for x in r:rows.append([arm,x['id'],x['node'],x['kind'],round(x['g'],4),*A(x['com']).round(4),x['source']])
  if arm=='F':
   q=np.array([list(solve_plane(x,z,a)[0]) for x,z,a in [(175,15,90),(175,15,80),(200,30,80),(250,35,65),(275,40,55),(295,20,30)]]+[[0,76.032,-73.825,-2.207,2.789]])
   M=grouped(r,100.)
   assert np.allclose(motion(q,0.,0.,M),gravity(batch(q),M),atol=1.e-8)
   print('TCP mm, static N m under 100g')
   for x,z in zip(project(q),gravity(batch(q),M)):print(x.round(1),z.round(3))
 if commit:
  with (D3/'mass_by_item.csv').open('w',newline='',encoding='utf-8-sig') as f:
   w=csv.writer(f);w.writerow(['arm','id','node','kind','g','X_mm','Y_mm','Z_mm','basis']);w.writerows(rows)
if __name__=='__main__':
 tabulate(TMP/sys.argv[1],sys.argv[2] if len(sys.argv)>2 else 'wirefinal',len(sys.argv)>3 and sys.argv[3]=='save')
