"""Trace dimensioned CAD section curves for the fabrication guide. Units in mm.
Closed loops in each part use the even-odd rule. Sections use installed meshes
before slicing and include intentional fastener overlaps. Reference only.
"""
from packet import *
import shapely as sh
dst=Path('04_cad/sections');dst.mkdir(exist_ok=True)
def polygons(s):
 if s.geom_type=='Polygon':yield s
 elif hasattr(s,'geoms'):
  for r in s.geoms:yield from polygons(r)
def xy(p):return np.round(p,5).tolist()
def boundaries(p):
 return [xy(q.coords) for r in polygons(p) for q in [r.exterior,*r.interiors]]
def project(m,i=0,j=1):
 u=np.array(m.triangles[:,:,[i,j]])
 ar=sh.polygons(u)
 combined=sh.union_all(ar[sh.area(ar)>1.e-8],grid_size=.0005)
 return boundaries(sh.simplify(combined,.015))
def cut(m,ix,v,out):
 n=np.eye(3)[ix]
 section=m.section(n,v*n)
 if section is None:return []
 loops=[]
 for line in section.discrete:
  q=line[:,out]
  if len(q)<4:continue
  e=np.linalg.norm(q[0]-q[-1]);assert e<.002,(e,v,ix)
  q[-1]=q[0]
  p=sh.Polygon(q)
  if p.area<1.e-8:continue
  loops+=boundaries(p.simplify(.0025))
 return loops
def run():
 d=installed('F');q=[0.,0.,0.,0.,2.789,41.475];z=topose(d,q,40)
 def mesh(k,m):return d[k]['mesh'].copy().apply_transform(m)
 def export(name,trans,keys,ix,level,out,frame):
  obj={}
  for k in keys.split():
   m=mesh(k,trans(k))
   if ix is None:shape=project(m,*out)
   else:shape=cut(m,ix,level,out)
   if shape:obj[k]=shape
   else:print('absent',k,name,flush=True)
  assert obj
  save_json(dst/(name+'.json'),dict(frame=frame,axis=ix,value=level,coordinates=out,parts=obj))
  print(name,len(obj),sum(len(v) for v in obj.values()),flush=True)
 G=lambda k:inv(GR0)@d[k]['tr']
 export('bearing',G,'F60 F63R bearing1 F65R bearing_bolt-18',0,.0117,[1,2],'G')
 export('sockets',G,'F60 rail1 rail2',0,59.985,[1,2],'G')
 export('slide',G,'F62R rail1 rail2 F63R F64R',0,30.005,[1,2],'G at width 40')
 export('mesh',G,'F61 F63R F63L bearing1 bearing2',2,.352,[0,1],'G at width 40')
 export('lug',lambda k:R('z',90.-(-90+np.rad2deg((-3+.911+2.512*.5-22.)/(2.512*18/(2*np.pi)))))@G(k),'F6horn F61 F6screw',0,.013,[1,2],'G rotated to a pair of keys')
 for name,cap in [('bus','F22'),('camera','F24')]:
  fn=lambda k:inv(d[cap]['tr'])@d[k]['tr']
  export(name,fn,'F20 '+cap,0,9.511,[1,2],cap+' local')
  export(name+'_web',fn,'F20 '+cap,0,5.117,[1,2],cap+' local')
 mp=lambda k:inv(d['F20']['tr'])@d[k]['tr']
 export('limb',mp,'F20 F22 F24',0,-11.999,[1,2],'F20 local')
 export('shoulder',lambda k:z[k],'F20 FM2H FM2I FM2 F20H3 F20H4 F20I3 F20I4',0,30.3992+4.94975,[1,2],'base reference')
 export('foot',lambda k:z[k],'F00',2,.031,[1,0],'base reference')
 export('clamp',lambda k:z[k],'F00',2,17.496,[1,0],'base reference')
 export('frame',G,'F60',None,None,[0,1],'G')
 export('horn',G,'F6horn',None,None,[0,1],'G')
 export('board',lambda k:inv(d['F02']['tr'])@d[k]['tr'],'FPCB_board',None,None,[0,1],'F02 local')
 export('profile',G,'F62L F62R',None,None,[0,2],'G at width 40')
if __name__=='__main__':run()
