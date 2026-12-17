"""Synchronized two-arm path clearance, table, clamp, board plugs, tray walls,
handled sample and nominal leads. This script has no robot or printer connection.
"""
from trace3d import *
from trial import *
def furniture(tr):
 # The divider and raised platforms are environmental reference boxes, not BOM items.
 if tr.down and not tr.lip:return {}
 if tr.lip:return {'divider':slab(107.,-9.,0.,tr.lip,9.,26.)}
 d={}
 for side in [-1,1]:
  m=tr.homebox(side)
  d['station'+str(side)]=tm.creation.box(extents=[53.,tr.platform,32.],
                       transform=m@T(0,-tr.object[1]/2.-tr.platform*.5,0))
 return d
def swept_bank():
 d=installed('F')
 z={k:v for k,v in d.items() if v['node']==5}
 parts=linkmeshes(z,40.)
 groups={'L':['F62L'],'R':['F62R'],'B':[k for k in parts if k not in ['F62L','F62R','F63L','F63R','F64L','F64R']],
         'L2':['F63L','F64L'],'R2':['F63R','F64R']}
 return {i:Item(compound(parts[k] for k in labels)) for i,labels in groups.items()}
def occupied(objs):
 return {i:obj for i,obj in enumerate(objs)}
def relative_parts(moving,node,width):
 for k,v in moving.items():
  v.update(node if k=='B' else node@change_width('F62'+k[0],width))
def frame_boxes(q,sz):
 return pts(q,tm.creation.box(extents=sz).bounding_box.vertices)
def body_gap(x,y,cap):
 out=cap
 for t in x.values():
  for z in y.values():
   if t.lower(z)>=out:continue
   if t.contact(z):return 0.
   out=min(out,t.distance(z))
 return out
def store_wire(a,q,bank):
 h=Harness(a,q);sp=splines(a,q,bank)
 (og,ok,cg,ck,lens),obs,cross=score_spans(h,sp,1)
 return sp,min(og,cg)
def with_leads(sp,external,cap=10.):
 g=cap
 lo=np.stack([o.b0 for o in external.values()])
 hi=np.stack([o.b1 for o in external.values()])
 for k,r in asranges(sp).items():
  p=sp[k]
  if not np.any(np.maximum(np.max(p.min(0)-hi,axis=1),np.max(lo-p.max(0),axis=1))<=g+r):continue
  d,w=caps_check(p,r,external,cap=g)
  g=min(g,d)
 return g
def bounds_meas(s,sp):
 vs=np.vstack([pts(m.tr,p) for m,p in zip(s.items,s.hull)])
 lo=vs.min(axis=0);hi=vs.max(axis=0)
 for k,p in sp.items():
  r=2. if k.startswith('C') else 1.6
  lo=np.minimum(lo,p.min(0)-r);hi=np.maximum(hi,p.max(0)+r)
 return lo,hi
class Cell:
 def __init__(self):
  self.left=Scene('L');self.right=Scene('F')
  self.fixed=fixtures('F')
  self.rigid=swept_bank()
  self.routes={a:read_bank(a,'d5') for a in 'FL'}
  self.cache={}
 def posture(self,s,q):
  a=s.arm
  key=a+','.join('%.7f'%v for v in q)
  if key not in self.cache:
   cls,ht,clr=s.test(q)
   if cls!='pass':raise ValueError(('body',a,cls,q,ht,clr))
   clamp=body_gap(occupied(s.items[1:]),self.fixed,12.)
   sp,w=store_wire(a,q,self.routes[a])
   low,high=bounds_meas(s,sp)
   self.cache[key]=[ht,clr,clamp,w,low,high]
   return self.cache[key],sp
  s.place(q)
  return self.cache[key],splines(a,q,self.routes[a])
 def check(self,tr,hz=20,write=True):
  tic=time.time();h=history(tr,hz)
  o=Item(tm.creation.box(extents=tr.object));sample={'item':o}
  stations={k:Item(v) for k,v in furniture(tr).items()}
  lo=np.full((2,3),np.inf);hi=-lo
  rows=[]
  f=self.right;l=self.left
  for i,t in enumerate(h['t']):
   width=h['width'][i];q=h['q'][i];o.update(h['box'][i])
   (hf,df,cf,gf,a,b),sp=self.posture(f,q)
   qL=h['leader'][i]
   (hl,dl,cl,gl,c,d),sl=self.posture(l,qL)
   lo=np.minimum(lo,[a,c]);hi=np.maximum(hi,[b,d])
   # Unified Y-slab lower bound including moving leads. Also test the triangle pair at the proper offset.
   separation=c[1]+SEPARATION-b[1]
   l.place(qL,T(0.,SEPARATION,0.))
   pair,pairid=l.pair(f,85.)
   # Replace the conservative swept gripper by its snapshot only for checking sample contact
   # and environmental surfaces. The wider swept shape is kept for whole-arm self checks.
   relative_parts(self.rigid,h['nodes'][5,i],width)
   rest=occupied(f.items[:-1]);rest.update({k:v for k,v in self.rigid.items() if k not in 'LR'})
   jaws={k:v for k,v in self.rigid.items() if k in ['L','R']}
   platform=body_gap({**rest,**jaws},stations,14.)
   grip=body_gap(jaws,sample,25.)
   other=body_gap(rest,sample,20.)
   station=body_gap(sample,stations,40.)
   z=frame_boxes(h['box'][i],tr.object)[:,2].min()
   expect=(width-tr.width)/2.
   # For a parked gripper away from the item, a gap may exceed the nominal opening.
   if h['on'][i]:assert abs(grip)<.006,('contact',i,grip)
   if expect>.02 and grip<.001:raise ValueError(('jaw contact',tr.name,i,grip,expect))
   if not tr.down:
    assert z>=tr.platform-.001,('item on shelf',i,z)
   qmin=min(df,dl)
   # Support case: tray set-down contact is intended only when the object stands on the table/platform.
   zhere=station if tr.lip else z-tr.platform
   if z<-.001 or zhere<-.001:raise ValueError(('item low',tr.name,i,z,zhere))
   env=with_leads(sp,{**stations,**sample,**self.fixed},6.)
   envL=with_leads(sl,self.fixed,6.)
   if min(cf,cl,env,envL,gf,gl,other,platform,pair,separation)<.01 or tr.lip and station<.001:
    raise ValueError(('blocked',tr.name,i,cf,cl,env,envL,gf,gl,other,platform,pair,separation,station))
   rows.append([t,h['stage'][i],hf,hl,df,dl,cf,cl,gf,gl,separation,pair,platform,other,grip,station,z,env,envL])
   if i%200==0:print(tr.name,i,len(h['t']),len(self.cache),round(time.time()-tic,1),flush=True)
  results=np.asarray(rows);w=results[h['stage']==7]
  hdr=['t_sec','stage','table_F','table_L','nonadjacent_F_cap4','nonadjacent_L_cap4','fixture_F_cap12','fixture_L_cap12','cable_F','cable_L',
       'interarm_y_bound','interarm_body_cap85','environment_cap14','item_nonjaw_cap20','jaw_to_item_cap25','item_to_furniture_cap40','item_bottom','wire_external_F_cap6','wire_external_L_cap6']
  rec=dict(rows=len(rows),Hz=hz,minima={k:v for k,v in zip(hdr[2:],results.min(axis=0)[2:])},while_turning={k:v for k,v in zip(hdr[2:],w.min(axis=0)[2:])},
      bounds_F=[lo[0],hi[0]],bounds_L=[lo[1],hi[1]],total_seconds=h['t'][-1],placement_delta_y=SEPARATION,stages=h['stage_names'])
  if write:
   save_json(OUT/(tr.name+'_clearance.json'),rec)
   table(OUT/(tr.name+'_clearance.csv'),hdr,rows)
  print(tr.name,'minima',results.min(axis=0).round(3),'swing',w.min(axis=0)[-6:].round(2),flush=True)
  return rec
if __name__=='__main__':
 c=Cell();hz=int(sys.argv[1]) if len(sys.argv)>1 else 20
 for j,tr in enumerate(testset()):
  if len(sys.argv)>2 and str(j) not in sys.argv[2:]:continue
  c.check(tr,hz,write=hz>=20)
