"""Manual axial insertion checks, in the local tool frame G.
The sign indicates initial displacement. Assembly is a move to zero (the CAD seat).
Rod clip flex and cutting the pilot thread are intentionally separate tests."""
from tool_sweep import *
def staged(w=82.):
 data={k:p for k,p in installed('F').items() if p['node']==5}
 return {k:Item(p['mesh'].copy().apply_transform(inv(GR0)@change_width(k,w)@p['tr'])) for k,p in data.items()}
def travel(parts,who,still,initial,step=.15,cap=1.):
 dv=A(initial);n=np.ceil(np.linalg.norm(dv)/step).astype(int)
 worst={}
 for k in who:
  m=parts[k]
  for j in still:
   obj=parts[j]
   if np.any(m.b1+np.maximum(dv,0)+cap<obj.b0) or np.any(m.b0+np.minimum(dv,0)-cap>obj.b1):continue
   gaps=[];cz=[]
   for i,z in enumerate(np.linspace(0,1,n+1)):
    m.update(T(z*dv))
    if m.lower(obj)>=cap:continue
    d=0. if m.contact(obj) else obj.distance(m)
    if d<cap:gaps.append((d,z*np.linalg.norm(dv)))
    if d<.0001:cz.append(z*np.linalg.norm(dv))
   if gaps:
    key=k+' / '+j
    worst[key]=dict(minimum=min(gaps)[0],where=min(gaps)[1],last_contact=max(cz,default=None),contacts=len(cz),steps=n+1)
   m.update(T(0,0,0))
 return worst
def output(label,a):
 print(label,[(k,round(v['minimum'],4),round(v['last_contact'],3) if v['contacts'] else '-') for k,v in a.items()],flush=True)
def insert():
 s=staged()
 report={}
 for k,obs,length in [('F63R',['F62R'],20.),('F64R',['F62R','F63R'],12.)]:
  for a in [0,1,2]:
   for side in [-1,1]:
    off=np.eye(3)[a]*side*length
    key=k+str(off)
    r=travel(s,[k],obs,off,.125,.51)
    output(key,r)
    report[key]=r
 save_json(OUT/'jaw_insertion.json',report)
def driver(item):
 spec=text_json(OUT/'driver_clearance_3.4.json')[item]
 x,y,z=spec['pos']
 return Item(tm.creation.cylinder(radius=3.90/2.,height=78.,sections=56,transform=T(x,y,z+39.12)))
def full():
 report={}
 for w in (40.,82.,84.):
  s=staged(w);jaw=[k for k in s if k.startswith(('rail','F62','F63','F64'))]
  bset=['F65R','F65L','bearing1','bearing2','bearing_bolt18','bearing_bolt-18']
  complete=jaw+bset+['F60']
  subt={}
  for end in ['42','49','50']:
   k='F6casebolt'+end
   v=driver(k)
   data=sorted((v.distance(s[p]),p) for p in complete if v.lower(s[p])<12.)
   subt[k]=data
   print(w,k,np.round(data[0][0],4),[(round(z,4),i) for z,i in data if z<1.6],flush=True)
  for name,mv,fixed,offset in [('drop_rods',jaw,bset+['F60'],[0,0,20.]),('close_tool',complete,['F61','F6screw','F6horn','F6servo13','F50'],[0,0,16.])]:
   results=travel(s,mv,fixed,offset,.100,.46);subt[name]=results
   output(name,results)
  report[w]=subt
 save_json(OUT/'tool_installation.json',report)
if __name__=='__main__':
 for k in sys.argv[1:]:
  if k=='probe':insert()
  if k=='hand':full()
