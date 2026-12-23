"""F50I, the monolithic F50 gripper frame and B201 screw-post extension.
All external dimensions in millimetres. U,V,N local design. Outputs use G or native F50.
"""
from solid import *
from carrier_specs import *
from contours import pocket
from shapely.geometry import Polygon, box
from scipy.interpolate import splprep,splev
DEFAULT='H1'
PARENT_SHA256='961dce9ad8f23b99f2ac87a83ae57597cc02993666f8b37ad37015520419ad88'
def rect(x0,x1,y0,y1,r,z0,z1):
 return prism([(x0,y0,r),(x1,y0,r),(x1,y1,r),(x0,y1,r)],2,z0,z1)
def window(interval,threshold=.46):
 # Clip density contours to safe lands, smoothing again after shrinkage.
 region,port,slots=geometry()
 small=box(-21.,-28.70,21.,21.).intersection(region.buffer(-1.93))
 for s in slots:small=small.difference(s.buffer(3.55))
 raw=pocket(interval,threshold,.36,.67,min_area=3.0,tol=.041)
 # Average the two sides of the symmetric solve before lifting into CAD.
 out=[]
 for p in raw:
  u=Polygon(p)
  if u.centroid.x<-.7:continue
  centered=abs(u.centroid.x)<=.7
  if centered:
   from shapely.affinity import scale
   u=u.union(scale(u,xfact=-1,origin=(0,0)))
  a=u.buffer(-.13).intersection(small).buffer(-1.08,quad_segs=12).buffer(1.08,quad_segs=12)
  if a.is_empty:continue
  for shape in ([a] if a.geom_type=='Polygon' else a.geoms):
   if shape.area<7.60:continue
   q=np.array([shape.exterior.interpolate(t).coords[0] for t in np.linspace(0,shape.length,max(42,int(shape.length/.23)))])
   tck,_=splprep(q.T,k=3,per=True,s=.076**2*len(q))
   w=np.array(splev(np.linspace(0,1.,max(24,int(shape.length/.64)),endpoint=False),tck)).T
   pp=Polygon(w)
   assert pp.is_valid and region.contains(pp) and pp.distance(region.boundary)>1.73
   out.append(w)
   if not centered:out.append(w[::-1]*[-1,1])
 # Leave at least a five-line web in the narrow junctions at the crown.
 # Apply equal set-back to the two adjacent contours, preserving the centre line.
 result=[]
 for i,p in enumerate(out):
  po=Polygon(p)
  near=min([po.distance(Polygon(w))for j,w in enumerate(out)if i!=j]+[50.])
  if near<2.18:
   b=po.buffer(-.5*(2.18-near)).buffer(-.92,quad_segs=15).buffer(.92,quad_segs=15)
   if b.is_empty or b.area<4.9:continue
   q=np.array([b.exterior.interpolate(t).coords[0]for t in np.linspace(0,b.length,max(75,int(b.length/.19)))])
   tck,_=splprep(q.T,k=3,per=True,s=.037**2*len(q))
   p=np.array(splev(np.linspace(0,1.,max(28,int(b.length/.55)),endpoint=False),tck)).T
  result.append(p)
 for i,p in enumerate(result):
  po=Polygon(p)
  assert min([po.distance(Polygon(w)) for j,w in enumerate(result)if i!=j]+[50.])>2.02
 return result
def outline(debug=False):
 # Sculpted root. Rear merges flush into F50. Tangent 1.1 and 2.2 mm blends.
 def plane_y(z,n):return YT+(cc*(z-ZT)-n)/ss
 backz=-41.80;frontz=-37.10
 yb=plane_y(backz,BACK);yf=plane_y(frontz,FACE)
 root=[(*loc(Y_JOIN,backz),),(*loc(yb,backz),1.12),(27.,BACK),(27.,FACE),(*loc(yf,frontz),2.22),(*loc(Y_JOIN,frontz),.97)]
 prof=prism(root,0,-25.,25.)
 panel=smooth(rim(),2,BACK,6.)
 panel=blend(panel,.58,lambda e:e.BoundingBox().zlen<.0001 and abs(e.Center().z-BACK)<1.e-5,'rounded bed edge')
 shell=ensure(panel.intersect(prof).clean(),'shell')
 if debug:
  for i,e in enumerate(shell.Edges()):
   print(i,e.geomType(),round(e.Length(),2),np.round(e.Center().toTuple(),3),round(e.BoundingBox().zlen,4))
 def edge(e):
  return e.geomType()=='BSPLINE' and e.Length()>65. and e.BoundingBox().zlen<1.e-4
 return blend(shell,.58,lambda e:edge(e) and abs(e.Center().z-FACE)<.0002,'organic rim')
def slot(su,sv):
 x0,y0=su*LOW_PITCH/2,sv*LOW_PITCH/2
 x1,y1=su*HIGH_PITCH/2,sv*HIGH_PITCH/2
 angle=math.degrees(math.atan2(y1-y0,x1-x0))
 L=math.hypot(x1-x0,y1-y0)+2*SLOT_R
 return cq.Workplane("XY",origin=(0,0,-6)).center(.5*(x0+x1),.5*(y0+y1)).slot2D(L,2*SLOT_R,angle).extrude(12.).val()
def carrier(study=DEFAULT):
 a=outline()
 a=holes(a,rect(*PORT,-5.,5.))
 port_edge=lambda e: (e.BoundingBox().zlen<1.e-5 and min(abs(e.Center().z-t) for t in (FACE,BACK))<1.e-5
  and max(abs(e.Center().x),abs(e.Center().y))<11.8 and e.Length()<25 and e.geomType()!='BSPLINE')
 a=blend(a,.60,port_edge,'service window')
 a=holes(a,*[cq.Solid.makeCylinder(RECESS_R,FACE-LAND_T+6,(x,y,-6.))for x,y in screw_centres(28.50)])
 a=blend(a,.22,lambda e:e.geomType()=='CIRCLE' and e.BoundingBox().zlen<1.e-5 and abs(e.Center().z-BACK)<1.e-5 and abs(e.Length()-RECESS_R*math.tau)<.02,'rear socket lips')
 a=holes(a,*[slot(*q)for q in screw_centres(2.)])
 def face(e):
  b=e.BoundingBox();x,y,z=e.Center().toTuple()
  return (b.zlen<1e-5 and min(abs(z-FACE),abs(z+LAND_T-FACE))<1.e-5 and max(abs(x),abs(y))<16.60 and min(abs(x),abs(y))>12.00 and e.Length()<7.)
 a=blend(a,.12,face,'slots')
 if study:
  w=window(study)
  measures=[]
  solid,port,slots=geometry()
  for i,p in enumerate(w):
   po=Polygon(p)
   measures.append(dict(area=po.area,bounds=po.bounds,nearest_edge=po.distance(solid.boundary),nearest_window=min([po.distance(Polygon(k)) for j,k in enumerate(w)if j!=i]+[100.])))
  print(study,len(w),'window areas',[round(q['area'],2)for q in measures],flush=True)
  save(TMP/(study+'_contours.json'),dict(holes=w,measurements=measures))
  a=holes(a,*[smooth(p,2,-5.,6.)for p in w])
  a=blend(a,.46,lambda e:e.geomType()=='BSPLINE' and e.BoundingBox().zlen<.0001 and e.Length()<62. and e.Length()>4. and min(abs(e.Center().z-t) for t in (FACE,BACK))<1.e-5,'SIMP window fillets')
 return ensure(a,'F50I mast')
def old():
 import hashlib
 f=D/'input'/'F50.step'
 if not f.exists():f=P/meta['F50']['step']
 assert hashlib.sha256(f.read_bytes()).hexdigest()==PARENT_SHA256
 return ensure(move(from_step(f),T(0.,0.,.20)),'base')
def build(key,trial=False):
 s=carrier(key)
 mast=move(s,CAM)
 nm=key if trial else ('mast' if key else 'blank')
 export(mast,TMP/nm)
 if trial or not key:return
 stock=old()
 shared=stock.intersect(mast)
 mrg=add(stock,mast)
 export(mrg,TMP/'combined',.012,.109)
 export(move(mrg,T(0,0,-.20)),TMP/'F50I',.012,.109)
 read=from_step(TMP/'combined.step')
 diff=stock.cut(read)
 v0=exactvol(stock);v1=exactvol(mast);v=exactvol(mrg);v2=exactvol(shared)
 result=dict(source_sha256=PARENT_SHA256,G_from_native=T(0,0,.2),stock_mm3=v0,camera_extension_mm3=v1,shared_mm3=v2,intersection_solids=len(shared.Solids()),combined_mm3=v,union_error_mm3=v-v0-v1+v2,missing_from_original_mm3=sum(exactvol(t)for t in diff.Solids()),entities=len(read.Solids()),valid=read.isValid())
 print('F50I join',result,flush=True)
 save(TMP/'join.json',result)
def report(keys):
 for study in keys:
  w=window(study)
  print(study,len(w),'openings')
  for i,a in enumerate(w):
   po=Polygon(a)
   if po.centroid.x<-.5:continue
   print('  ',round(po.area,2), np.round(po.bounds,2),round(min(po.distance(Polygon(t))for j,t in enumerate(w)if i!=j),3))
if __name__=='__main__':
 for arg in sys.argv[1:]:
  if arg=='edges':outline(True)
  elif arg=='plain':build(None)
  elif arg.startswith('info='):report(arg.split('=')[1].split(','))
  elif arg=='final':build(DEFAULT)
  else:build(arg,True)
